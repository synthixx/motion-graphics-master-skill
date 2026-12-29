// The five pictures on the clips of the stage demo: one pocket camera, five shots, made with stage.js. Rebuild: python film/stage-demo/clips/make.py
import { stage } from '/lib/stage.js';
const W = 640, H = 720;
/* ground, body, grip, eye, look, fov, lens blur */
const SHOTS = [['#F2C14E', '#F7F4EC', '#23302F', [2.1, 1.5, 3.6], [0, .52, 0], 28, .03], ['#2F6FDE', '#F7F4EC', '#1E2A44', [1.3, .95, 2.7], [.12, .55, .2], 28, .04], ['#BFE3D0', '#1F6F5C', '#15322B', [.01, 4.4, .9], [0, .3, .1], 27, .02],
  ['#C9BDF2', '#F7F4EC', '#3B2F63', [-2.6, .55, 2.5], [0, .5, 0], 27, .05], ['#F4E3CF', '#2B59C3', '#14234A', [-.9, 1.9, 3.4], [.05, .5, 0], 26, .03]];
let S = [];
export default {
  w: W, h: H, fps: 1, dur: 5, live: true, grain: 0, marks: [0, 1, 2, 3, 4],
  async load() {
    for (const [ground, body, grip, eye, look, fov, lens] of SHOTS) {
      const s = await stage({ w: W, h: H, ground, sun: [-.55, .7, .5], soft: .2, reach: 2.2 }), T = s.THREE, put = (m, x, y, z) => { m.position.set(x, y, z); m.castShadow = m.receiveShadow = true; s.scene.add(m); return m; };
      const metal = new T.MeshPhysicalMaterial({ color: '#D9DDE3', metalness: 1, roughness: .28 }), dark = new T.MeshPhysicalMaterial({ color: '#14171C', roughness: .45, clearcoat: .4 }), glass = new T.MeshPhysicalMaterial({ color: '#0B1A3A', roughness: .04, clearcoat: 1, envMapIntensity: 3 });
      const tube = (r, len, mat, x, y, z, up) => { const m = put(new T.Mesh(new T.CylinderGeometry(r, r, len, 72), mat), x, y, z); if (!up) m.rotation.x = Math.PI / 2; return m; };
      put(s.slab({ w: 1.7, h: 1, d: .5, r: .2, edge: .07, color: body }), 0, .5, 0); put(s.slab({ w: 1.72, h: .56, d: .515, r: .05, edge: .03, color: grip, rough: .8, coat: 0 }), 0, .47, 0);
      tube(.4, .16, metal, .16, .47, .32); tube(.36, .34, dark, .16, .47, .42); tube(.33, .05, metal, .16, .47, .6); tube(.25, .02, glass, .16, .47, .625);
      put(new T.Mesh(new T.TorusGeometry(.29, .035, 24, 72), dark), .16, .47, .625); put(s.slab({ w: .3, h: .15, d: .06, r: .035, edge: .015, color: '#0E1420', rough: .1, coat: 1 }), -.52, .85, .245);
      tube(.12, .09, metal, .55, 1.04, 0, true); tube(.07, .05, new T.MeshPhysicalMaterial({ color: '#F2C14E', roughness: .35, clearcoat: .6 }), .55, 1.1, 0, true); tube(.16, .1, metal, -.5, 1.04, 0, true);
      s.pose = () => ({ eye, look, fov, lens, focus: [.16, .47, .62] }); S.push(s);
    }
  },
  prepare: (t, q) => S[Math.min(4, Math.floor(t))].prepare(t, q),
  draw(g, t) { S[Math.min(4, Math.floor(t))].draw(g); },
};
