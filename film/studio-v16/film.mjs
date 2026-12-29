// Synthixx Studio, 15 s, 1080x1920, 80 BPM: one take along her timeline. The cards are in visuals.md, colours and material in design.json.
// The road runs along +x, away from us; +z is right, +y is up. Clips lie on it, so the row of a tall film goes up the screen.
import { clamp, mix, curve, go, track, smooth, hash, TAU, fonts } from '/lib/film.js';
import { ui } from '/lib/ui.js';
import { stage, slabGeometry, THREE as T } from '/lib/stage.js';
const W = 1080, H = 1920, D = await (await fetch('/design.json')).json(), C = Object.fromEntries(Object.entries(D.colour).map(([k, v]) => [k, v.hex]));
const TOP = .3, WIDE = 1.7, THICK = .09, GAP = .42, BAND = .3, END = 17.45;                                           // the road's height; clips: width, thickness; gaps; the clear strip of a clip; where the row ends
const LONG = [.98, 1.06, 1, 1.02, 1.12, 1.08, 1.14, 1.06, 1.1], N = LONG.length, SAID = ['wet clay', 'on the wheel', 'open it', 'the foot', 'higher', 'wider', 'slowly', 'the neck', 'done.'];
const WORDS = { 8: 'Nothing', 7: 'moves', 6: 'without', 5: 'your', 4: 'yes.' };

/* ---- when: beats of .75 s ---- */
const CHOP = 1.125, SLAM = 1.15, RISE = 2.8125, TYPE = 4.125, SEND = 5.625, RUN = 6.09, SPLIT = 6.9375, PRESS = 10.5, HOME = 12.9375, JOIN = 13.275, STONE = 13.5;
const LAND = (i) => 10.875 + (8 - i) * .09375, CUT = (j) => 7.25 + (j - 3) * .25, CAP = (i) => 7.375 + (8 - i) * .25, SHUT = LAND(4) + .06, LIFT = (i) => 8.5 + (i - 4) * .05;
const TEXT = 'Cut the pauses, add captions.', KEYS = [...TEXT].reduce((a, c, i) => (a.push((a.at(-1) ?? TYPE) + (i ? .026 + .034 * hash(i * 3.1) + (c === ' ' ? .016 : 0) + (TEXT[i - 1] === ',' ? .09 : 0) : 0)), a), []);

/* ---- where ---- */
const gap = (j, t) => GAP * (j < 2 ? 0 : j === 2 ? 1 - go(t, SLAM, .17, 'leave') : 1 - go(t, SHUT + (7 - j) * .035, .24, 'move'));
const near = (i, t) => { let x = END; for (let k = N - 1; k >= i; k--) x -= LONG[k] + (k < N - 1 ? gap(k, t) : 0); return x; };      // the near edge of clip i; the far end of the row never moves
const glass = (i, t) => i < 4 ? 0 : go(t, CAP(i) + .1, .3, 'sine') * (1 - go(t, LAND(i) - .2, .16, 'sine'));
const high = (i, t) => i < 4 ? 0 : .52 * go(t, LIFT(i), .55, 'drop') * (1 - clamp((t - LAND(i) + .2) / .2) ** 2.4) + (t < PRESS ? .012 * Math.sin(TAU * (t * .4 + i * .17)) * go(t, LIFT(i) + .3, .4) : 0);
const seconds = (t) => 42 - 11 * go(t, LAND(8), .52, 'move');
const STAND = new T.Quaternion().setFromRotationMatrix(new T.Matrix4().makeBasis(new T.Vector3(0, 0, 1), new T.Vector3(0, 1, 0), new T.Vector3(-1, 0, 0))), tip = new T.Quaternion(), AX = new T.Vector3(1, 0, 0);
const put = (m, x, y, z, lean = -90) => { m.position.set(x, y, z); m.quaternion.copy(STAND).multiply(tip.setFromAxisAngle(AX, lean * Math.PI / 180)); return m; };   // lean 0 = stands and looks at us, -90 = lies on its back

/* ---- the one place from which the forty pieces are the mark. Heights and widths there are tangents: size / distance ---- */
const P = [12.7, TOP + 1, 0], WALL = { w: .262, top: .205, foot: -.2, low: -.035 }, COLS = 8, ROWS = 5, FLAT = 5, MARK = { w: .222, y: .076 };
const PIECES = Array.from({ length: COLS * ROWS }, (_, n) => { const c = n % COLS, r = Math.floor(n / COLS), s = hash(n * 5.7 + 2), d = 5 + r * .95 + s * .9; return { c, r, d, at: 11.75 + (d - 5) * .085 + hash(n) * .05 }; });

const blank = (w, h) => Object.assign(document.createElement('canvas'), { width: w, height: h });
const texture = (c) => { const x = new T.CanvasTexture(c); x.colorSpace = T.SRGBColorSpace; return x; };
const say = (s, w, h, size, color, { weight = 600, stretch = 1, align = 'center' } = {}) => { const c = blank(w, h), g = c.getContext('2d'); g.font = `${weight} ${size}px Geist`; g.letterSpacing = `${-.03 * size}px`; g.textAlign = align; g.textBaseline = 'alphabetic'; g.fillStyle = color; g.translate(align === 'center' ? w / 2 : 0, h / 2); g.scale(1, stretch); g.fillText(s, 0, size * .34); return texture(c); };

let S;
export default {
  w: W, h: H, fps: 30, dur: 15, live: true, marks: [.4, 1.2, 2.3, 3.6, 4.9, 6.5, 7.3, 7.9, 8.7, 9.7, 10.55, 11.1, 12.45, 13.15, 14.7],
  async load() {
    await fonts({ Geist: '/fonts/Geist-VF.ttf' });
    const pic = (src) => new Promise((ok, no) => { const i = new Image(); i.onload = () => ok(i); i.onerror = () => no(new Error(`missing ${src}: python film/studio-v16/footage.py`)); i.src = src; });
    const reel = await Promise.all(LONG.map((_, n) => Promise.all(Array.from({ length: 60 }, (_, f) => pic(`/clips/${n}/${String(f).padStart(2, '0')}.jpg`))))), sx = await pic('/assets/synthixx-sx.png');
    const field = await ui('/ui/field.html', { w: 1080, h: 254, k: 1.4, state: (t, $) => { const n = KEYS.filter((k) => k <= t).length; $('.hint').style.display = n ? 'none' : ''; $('.typed').textContent = TEXT.slice(0, n); $('i').style.height = n ? '' : '112px'; $('i').style.verticalAlign = n ? '' : '-22px'; $('i').style.opacity = n && n < TEXT.length || t % .5 < .28 ? 1 : 0;
      $('.send').style.transform = `scale(${(1 - .12 * go(t, SEND, .07, 'start') + .12 * go(t, SEND + .09, .12)).toFixed(3)})`; $('main').style.opacity = (1 - go(t, SEND + .1, .16, 'sine')).toFixed(3); } });
    const accept = await ui('/ui/accept.html', { w: 480, h: 160, k: 2 }), clock = await ui('/ui/clock.html', { w: 480, h: 220, k: 2, state: (t, $) => { if (!$('.ones').textContent) { const d = (n) => Array.from({ length: n + 2 }, (_, i) => i % n).join('\n'); $('.ones').textContent = d(10); $('.tens').textContent = d(6); }
      const v = seconds(t), one = v % 10, ten = Math.floor(v / 10) + clamp(one - 9); $('.ones').style.transform = `translateY(${(-one).toFixed(3)}em)`; $('.tens').style.transform = `translateY(${(-ten).toFixed(3)}em)`; } });
    const tags = await Promise.all(['Cuts', 'Captions'].map((s, i) => ui('/ui/tag.html', { w: i ? 380 : 230, h: 110, k: 1.6, state: (t, $) => { $('span').textContent = s; $('main').className = i ? '' : 'dark'; } })));

    S = await stage({ w: W, h: H, ground: C.ground, soft: .15, reach: 6 }); const add = (m, to = S.scene) => (to.add(m), m), white = { color: C.surface };
    /* the road, with its seconds down the left side */
    put(add(S.slab({ w: 2.2, h: 44, d: TOP, r: .1, edge: .03, ...white })), 14, TOP / 2, 0);
    const rule = blank(96, 8192), rg = rule.getContext('2d'); rg.fillStyle = C.quiet; rg.font = '500 34px Geist'; for (let s = 0; s <= 42; s++) { const y = 8180 - s * 190; rg.globalAlpha = s % 5 ? .55 : 1; rg.fillRect(6, y - 2, s % 5 ? 22 : 40, 4); if (s % 5 === 0) rg.fillText(`0:${String(s).padStart(2, '0')}`, 8, y - 14); }
    const long = END - near(0, 0); put(add(S.print({ w: .19 * long / 12.94, h: long * 8192 / 7980, map: texture(rule), lit: .1 })), near(0, 0) + long * .513, TOP + .001, -.98);
    /* nine clips of one reel: slab, picture, and the clear strip with its sound */
    const clips = LONG.map((l, i) => { const m = add(S.slab({ w: WIDE, h: l, d: THICK, r: .075, edge: .04, ...white })), ch = Math.round(960 * (l - .05) / (WIDE - .05)), c = blank(960, ch), map = texture(c), face = add(S.print({ w: WIDE - .05, h: l - .05, map, lit: .4, front: true }), m); face.position.z = THICK / 2 + .001; return { m, c, map, ch, g: c.getContext('2d'), face, i, l, key: '' }; });
    const paint = (o, t) => { const k = glass(o.i, t), f = Math.floor((t * 12 + o.i * 5) % 60), cap = o.i < 4 ? 0 : clamp((t - CAP(o.i)) / .16) * (1 - go(t, 8.75, .3, 'sine') * (1 - go(t, LAND(o.i) - .05, .2, 'sine'))) * (1 - go(t, 12.2, .4, 'sine')), key = `${f} ${k.toFixed(2)} ${cap.toFixed(2)}`; if (key === o.key) return; o.key = key; const g = o.g, b = Math.round(BAND * 960 / WIDE), h = o.ch - b, im = reel[o.i][f], r = 960 / h > 16 / 9 ? 960 / 16 : h / 9;
      g.clearRect(0, 0, 960, o.ch); g.save(); g.beginPath(); g.roundRect(0, 0, 960, h, 30); g.clip(); g.drawImage(im, 480 - r * 8, h / 2 - r * 4.5, r * 16, r * 9); 
      if (cap > 0) { const s = g.createLinearGradient(0, h * .55, 0, h); s.addColorStop(0, 'rgba(10,12,18,0)'); s.addColorStop(1, `rgba(10,12,18,${.62 * cap})`); g.fillStyle = s; g.fillRect(0, h * .55, 960, h); g.globalAlpha = cap; g.fillStyle = C.surface; g.font = '600 72px Geist'; g.letterSpacing = '-2px'; g.textAlign = 'center'; g.fillText(SAID[o.i], 480, h - 34 + 30 * (1 - curve.start(cap))); } g.restore();
      g.globalAlpha = 1 - k; g.fillStyle = C.ink; if (k < 1) for (let n = 0; n < 104; n++) { const a = b * .62 * (.12 + .88 * hash(o.i * 71 + n) * Math.abs(Math.sin(n * .21 + o.i * 2))); g.fillRect(16 + n * 9, h + b / 2 + 4 - a / 2, 4, a); } g.globalAlpha = 1; o.map.needsUpdate = true; };
    /* the gaps: a floor each; two of them hold the first sentence */
    const floors = LONG.slice(1).map((_, j) => { const m = add(S.slab({ w: WIDE, h: GAP, d: .02, r: .03, edge: .005, color: C.shade, rough: .6, coat: 0 })); m.castShadow = false; if (j === 2 || j === 3) { const p = add(S.print({ w: WIDE, h: GAP, map: say(j === 2 ? 'Still cutting out' : 'pauses?', 1360, 336, 124, C.surface, { stretch: 1.62 }), lit: .5 }), m); p.position.set(0, .055, .011); m.userData.words = p; } return m; });
    /* her last word, one piece of it under each slab that waits */
    const under = Object.entries(WORDS).map(([i, s]) => [+i, add(S.print({ w: WIDE, h: .42, map: say(s, 1360, 336, 172, C.ink, { stretch: 1.2 }), lit: .1 }))]);
    /* the third sentence lies on the ground beside the road; a line of it is there when the helpers have passed */
    const ground = ['Your AI', 'edits the', 'timeline.'].map((s) => add(S.print({ w: 1.6, h: .4, map: say(s, 1360, 340, 250, C.ink, { align: 'left' }), lit: .1 })));
    /* the blade */
    const blade = new T.Group(), steel = { color: '#E9EDF2', more: { metalness: .72, clearcoat: 0, envMapIntensity: 2.2 }, rough: .3 }; put(blade, 0, 0, 0, 0); S.scene.add(blade); blade.add(S.slab({ w: 1.84, h: .3, d: .024, r: .012, edge: .01, ...steel })); const spine = S.slab({ w: 1.9, h: .07, d: .07, r: .034, edge: .03, color: C.ink, rough: .5 }); spine.position.y = .17;
    const bc = blank(1024, 160), bg = bc.getContext('2d'), sheen = bg.createLinearGradient(0, 0, 1024, 160); [[0, '#C9D1DB'], [.22, '#F6F8FA'], [.36, '#AEB8C5'], [.6, '#DDE3EA'], [.78, '#98A3B2'], [1, '#D3DAE2']].forEach(([k, c]) => sheen.addColorStop(k, c)); bg.fillStyle = sheen; bg.fillRect(0, 0, 1024, 160); for (let i = 0; i < 260; i++) { bg.globalAlpha = .1 + .12 * hash(i); bg.fillStyle = hash(i * 3) > .5 ? '#FFFFFF' : '#5E6878'; bg.fillRect(-200 + 700 * hash(i * 7), 160 * hash(i * 11), 300 + 800 * hash(i * 5), 1); } bg.globalAlpha = 1; const hone = bg.createLinearGradient(0, 132, 0, 160); hone.addColorStop(0, '#FFFFFF00'); hone.addColorStop(.15, '#FFFFFF'); hone.addColorStop(1, '#E4EAF0'); bg.fillStyle = hone; bg.fillRect(0, 132, 1024, 28);
    const face = S.print({ w: 1.82, h: .28, map: texture(bc), lit: .25, front: true }); face.position.z = .0125; blade.add(face); blade.add(spine);
    /* the field; later the drop; later two drops */
    const bar = add(S.slab({ w: 1.66, h: .39, d: .11, r: .19, edge: .045, ...white })), text = add(S.print({ w: 1.66, h: .39, ui: field, lit: .3, front: true }), bar); text.position.z = .057;
    const halves = [0, 1].map(() => add(S.slab({ w: .3, h: .3, d: .3, r: .15, edge: .15, ...white })));
    /* two helpers, drawn like the ones of the Studio: an arrow, and a name whose upper left corner points at it */
    const arrow = new T.Shape(); [[0, 0], [0, -.40], [.105, -.305], [.18, -.46], [.25, -.425], [.18, -.28], [.32, -.27]].forEach(([x, y], i) => i ? arrow.lineTo(x, y) : arrow.moveTo(x, y)); arrow.closePath();
    const pointer = (color, tag) => { const G = new T.Group(), a = new T.Mesh(new T.ExtrudeGeometry(arrow, { depth: .035, bevelThickness: .016, bevelSize: .02, bevelSegments: 5 }), new T.MeshPhysicalMaterial({ color, roughness: .3, clearcoat: .7 })); a.castShadow = a.receiveShadow = true; G.add(a); if (tag) { const w = tag.w / 380 * .74, m = S.slab({ w, h: .215, d: .05, r: .07, edge: .02, color, ui: tag, lit: .3 }); m.position.set(.3 + w / 2, -.5, .02); G.add(m); } return add(G); };
    const cuts = pointer(C.ink, tags[0]), caps = pointer(C.surface, tags[1]), hers = pointer(C.ink);
    /* what she has in front of her */
    const desk = new T.Group(); S.scene.add(desk); desk.add(S.slab({ w: 1.42, h: .5, d: .1, r: .1, edge: .035, ...white })); const watch = S.print({ w: .62, h: .284, ui: clock, lit: .25 }); watch.position.set(-.36, 0, .052); desk.add(watch); const yes = S.slab({ w: .66, h: .3, d: .1, r: .085, edge: .035, color: C.accent, ui: accept, lit: .12 }); desk.add(yes);
    /* forty slabs that carry the mark, seen from P; and the one stone they become */
    const WH = Math.round(1200 * (WALL.top - WALL.foot) / WALL.w), wall = blank(1200, WH), wg = wall.getContext('2d'), px = 1200 / WALL.w; wg.fillStyle = C.surface; wg.fillRect(0, 0, 1200, WH); const mw = MARK.w * px, mh = mw * sx.height / sx.width; wg.drawImage(sx, 600 - mw / 2, (WALL.top - MARK.y) * px - mh / 2, mw, mh); const seen = texture(wall), low = WALL.low;
    const pieces = PIECES.map((o) => { const w = WALL.w / COLS * o.d, top = low + (WALL.top - low) * (o.r + 1) / ROWS, h = (top * o.d + P[1]) - TOP, m = add(S.slab({ w: w - .004, h, d: .16, r: .012, edge: .006, ...white })), f = S.print({ w: w - .006, h: h - .004, map: seen, lit: .16, front: true }), uv = f.geometry.attributes.uv, x0 = o.c / COLS, x1 = (o.c + 1) / COLS, v = (tan) => 1 - (WALL.top - tan) * px / WH, y0 = v((TOP - P[1]) / o.d), y1 = v(top);
      uv.setXY(0, x0, y1); uv.setXY(1, x1, y1); uv.setXY(2, x0, y0); uv.setXY(3, x1, y0); f.position.z = .081; m.add(f); return { ...o, m, h }; }); seen.wrapS = seen.wrapT = T.ClampToEdgeWrapping;
    const sh = (WALL.top - WALL.foot) * FLAT, sw = WALL.w * FLAT, stone = add(S.slab({ w: sw, h: sh, d: .2, r: .05, edge: .022, ...white })), front = S.print({ w: sw - .05, h: sh - .05, map: seen, lit: .16, front: true }); front.position.z = .1012; stone.add(front);
    const nc = blank(1400, 200), ng = nc.getContext('2d'), nt = texture(nc), name = S.print({ w: sw * .92, h: sw * .92 / 7, map: nt, lit: .1, front: true }); name.position.set(0, (-.098 - (WALL.top + WALL.foot) / 2) * FLAT, .1015); stone.add(name); let lit0 = -1;

    /* ---- the camera: one path from the first picture to the last ---- */
    const g2 = near(2, 0) + LONG[2] + GAP / 2, g3 = near(3, 0) + LONG[3] + GAP / 2, mid = near(6, 0) + .3;
    const view = (x, y, z, X, Y, Z, over = 0, roll = 0, lens = .02) => [x, y, z, X, Y, Z, over, roll, lens];
    const OPTIONS = { 1: { 0: view(g2 - 5.2, 5.6, -2.4, g2 + 1.6, 0, .3), 9: view(11.45, 11, 0, 13.85, 0, 0, 1, 0), 13: view(9.4, 6.5, -5.5, 17.6, .8, 0) }, 2: { 0: view(g2 - 2.6, 1.05, -1.5, g2 + 2.4, .2, .3), 9: view(6.05, 2.1, -3.6, 13.45, .5, .2), 13: view(12.7, .5, -1.7, 17.6, 1.3, 0) } };
    const path = smooth(track([
      [0, view(g2 - 4.9, 3.05, -.35, g2 + .35, .1, 0)], [1.1, view(g2 - 4.7, 2.95, -.25, g2 + .4, .1, 0), 'sine'], [2, view(g3 - 4.5, 2.8, .1, g3 + .5, .1, 0), 'move'], [2.75, view(g3 - 4.45, 2.72, .15, g3 + .5, .1, 0), 'sine'],
      [3.45, view(g3 - 4.75, 1.35, 1.5, g3 + .2, .12, .06, 0, 0, .016), 'move'], [5.65, view(g3 - 4.6, 1.3, .7, g3 + .2, .16, .03, 0, 0, .016), 'sine'], [6.3, view(g3 - 2.4, 4.6, 0, g3 + 1.6, .2, 0, .25, .05), 'sine'],
      [7.15, view(mid - .5, 9.4, .4, mid, 0, .2, 1, .5), 'move'], [8.5, view(mid + .5, 11.2, .42, mid + .55, 0, .42, 1, .42), 'sine'], [9.35, view(g3 - 4, 7.1, -1.6, g3 + 2.75, .15, -.1, 0, 0, .009), 'move'], [PRESS, view(g3 - 3.8, 6.9, .5, g3 + 2.7, .15, -.12, 0, 0, .009), 'sine'], [SHUT + .12, view(g3 - 3.5, 6.7, .6, g3 + 2.8, .15, -.1, 0, 0, .012), 'sine'],
      [11.95, view(9.4, 2.1, .9, 15.6, .5, .1), 'move'], [12.4, view(11.5, 2.2, 2.1, 17.6, .95, 0), 'sine'], [HOME - .08, view(...P, P[0] + 6, P[1], 0, 0, 0, .012), 'move'], [16, view(...P, P[0] + 6, P[1], 0, 0, 0, .012)],
    ]), .07);

    /* each word lies where the eye meets the road through the clear strip of its slab */
    const behind = (i, t, eye) => { const u = (THICK / 2 + high(i, t)) / (eye[1] - TOP); return (near(i, t) + BAND * (.46 - .075 * (i - 4)) - eye[0] * u) / (1 - u); };
    S.pose = (t) => {
      const day = go(t, RUN - .1, .7, 'sine'), punch = (at, k) => k * Math.exp(-Math.max(0, t - at) * 11) * (t >= at ? 1 : 0);
      clips.forEach((o) => { const x = near(o.i, t) + o.l / 2 - .004 * (t > SLAM + .17 && o.i === 3 ? punch(SLAM + .17, 1) * 6 : 0), up = high(o.i, t), k = glass(o.i, t); put(o.m, x, TOP + THICK / 2 + up, 0, -90 + 13 * clamp(up / .5)); S.clear(o.m, k, { map: o.map, floor: TOP }); paint(o, t); });
      floors.forEach((m, j) => { const g = gap(j, t); m.visible = g > .012; m.scale.y = Math.max(.01, g / GAP); put(m, near(j + 1, t) - g / 2, TOP + .012, 0); m.material[1].color.set(C.shade).lerp(new T.Color(C.accent), j === 2 ? 1 : j < 3 ? 0 : Math.max(go(t, CUT(j), .08), j === 3 ? 1 - go(t, RISE + .1, .3, 'sine') : 0)); if (m.userData.words) m.userData.words.visible = t < RISE + .16; m.material[0].color.copy(m.material[1].color); });
      under.forEach(([i, m]) => { const a = go(t, 8.95 + (8 - i) * .06, .35, 'sine'); m.visible = a > 0 && t < LAND(i) + .05; m.material.opacity = a; put(m, behind(i, t, path(t)), TOP + .004, 0); });
      ground.forEach((m, n) => { const a = go(t, [7.19, 7.5, 7.81][n], .4, 'start'); m.visible = a > 0 && t < 9.1; m.material.opacity = clamp(a * 1.6) * (1 - go(t, 8.75, .3, 'sine')); put(m, mid + 1.5 - n * .42 - .16 * (1 - a), .004, 2.03); });
      /* the blade works by hand, over and over, until the sentence stops it */
      const over = go(t, 1.42, .5, 'move'), air = track([[0, .5], [.95, .56, 'sine'], [CHOP, 0, 'leave'], [SLAM - .02, 0], [1.6, .6, 'start'], [2.4, .56, 'sine'], [2.79, .36, 'leave'], [RISE + .55, 4.5, 'leave']])(t); blade.visible = t < RISE + .55; put(blade, mix(g2, g3, over) + GAP * .42, TOP + .16 + air, 0, -22 * clamp(air));
      /* sentence → glass → drop */
      const rise = go(t, RISE, .5, 'drop'), u = go(t, SEND + .13, .34, 'move'), run = go(t, RUN, SPLIT - RUN, 'sine'), v = Math.sin(Math.PI * clamp((t - RUN) / (SPLIT - RUN))), hx = mix(g3, mid, run), away = t >= SPLIT; bar.visible = t > RISE && !away; text.visible = u < .5;
      if (bar.visible) { const w = mix(1.66, .4, u), h = mix(.39, .4, u), d = mix(.11, .4, u), r = mix(.19, .2, u), e = mix(.045, .2, u); if (bar.userData.u !== u) { bar.geometry.dispose(); bar.geometry = slabGeometry(w, h, d, r - 1e-3, e - 2e-3); bar.userData.u = u; Object.assign(bar.userData.size, { w, h, d }); }
        put(bar, hx, mix(-.12, TOP + .28, rise) + .03 * Math.sin(Math.PI * u), 0, 0); bar.scale.set(1 - .16 * v, mix(1, .5, go(t, RUN - .12, .25, 'sine')), 1 + .55 * v); S.clear(bar, 1, { floor: TOP + THICK, colour: '#FFFFFF', ior: mix(1.5, 1.42, u) }); }
      const tear = go(t, SPLIT, .3, 'move'), gone = go(t, SPLIT + .16, .2, 'sine'); halves.forEach((m, i) => { m.visible = away && gone < 1; const s = i ? 1 : -1; put(m, mid + s * .62 * tear, TOP + .28, s * .2 * tear, 0); const k = 1.05 * (1 - gone); m.scale.set(k * (1 - .15 * Math.sin(Math.PI * tear)), .62 * k, k * (1 + .7 * Math.sin(Math.PI * tear))); S.clear(m, 1, { floor: TOP + THICK, colour: '#FFFFFF', ior: 1.42 }); });
      /* two helpers at work: each stands still for a moment where it does something */
      const way = (stops) => track([[SPLIT + .1, stops[0]], ...stops.slice(1).flatMap(([at, x, z], i) => [[at - .05, [x, z], 'move'], [at + .05, [x, z]]])]);
      const show = go(t, SPLIT + .18, .2, 'pop') * (1 - go(t, 8.72, .3, 'leave')), A = way([[mid - .5, -.1], ...[3, 4, 5, 6, 7].map((j) => [CUT(j), near(j + 1, 0) - GAP / 2, -.35 + .5 * hash(j)])])(t), B = way([[mid + .5, .1], ...[8, 7, 6, 5, 4].map((i) => [CAP(i), near(i, 0) + .34, .05 + .3 * hash(i + 9)])])(t), dip = (f) => .13 * Math.max(...[3, 4, 5, 6, 7].map((j) => Math.exp(-(((t - f(j)) / .055) ** 2))));
      [[cuts, A, CUT], [caps, B, (j) => CAP(j + 1)]].forEach(([m, [x, z], f], i) => { m.visible = show > .01; put(m, x + (i ? 1.2 : -.9) * go(t, 8.72, .3, 'leave'), TOP + .72 - dip(f), z, -84); m.scale.setScalar(Math.max(.01, show * 1.25)); });
      /* her yes */
      const down = .062 * (go(t, PRESS - .05, .07, 'leave') - .45 * go(t, PRESS + .1, .25)), out = go(t, SHUT + .02, .3, 'leave'), come = go(t, 8.8125, .55, 'drop'); desk.visible = come > 0 && out < 1; put(desk, g3 - .5 - 1.2 * out - .5 * (1 - come), TOP + .75 - 1.6 * out - 1.2 * (1 - come), 0, -40); yes.position.set(.32, 0, .1 - down); yes.scale.setScalar(1);
      const reach = go(t, 9.9375, .5, 'move'), back = go(t, PRESS + .16, .4, 'leave'); hers.visible = reach > 0 && back < 1; put(hers, g3 - .74 - .5 * (1 - reach) - .5 * back, TOP + .92 + .2 * (1 - reach) - (reach === 1 ? down * 1.1 : 0), mix(1.6, .56, reach) + 1.3 * back, -38); hers.scale.setScalar(.92);
      /* forty pieces, one mark, one stone */
      const join = go(t, JOIN, STONE - JOIN, 'leave'), whole = t >= STONE; pieces.forEach((o) => { const u = go(t, o.at, .3, 'drop'); o.m.visible = u > .004 && !whole; const d = mix(o.d, FLAT + o.r * .012, join), s = d / o.d, z = ((o.c + .5) / COLS - .5) * WALL.w * d; put(o.m, P[0] + d, P[1] + (TOP + o.h / 2 - P[1]) * s - (1 - u) * o.h, z, 0); o.m.scale.setScalar(s); });
      stone.visible = whole; put(stone, P[0] + FLAT + .1, TOP + sh / 2, 0, 0);
      const sweep = go(t, 13.6875, .55, 'sine'); if (sweep !== lit0) { lit0 = sweep; ng.clearRect(0, 0, 1400, 200); ng.font = '600 178px Geist'; ng.letterSpacing = '-6px'; ng.textAlign = 'center'; ng.textBaseline = 'alphabetic'; const f = ng.createLinearGradient(0, 0, 1400, 0), e = sweep * 1.25; f.addColorStop(clamp(e - .25), C.ink); f.addColorStop(clamp(e - .02), C.accent); f.addColorStop(clamp(e), 'rgba(216,20,28,0)'); ng.fillStyle = f; ng.fillText('Synthixx Studio', 700, 156); nt.needsUpdate = true; }
      const alt = globalThis.film?.option && OPTIONS[globalThis.film.option]?.[t < 3 ? 0 : t < 12 ? 9 : 13], [ex, ey, ez, lx, ly, lz, top, roll, lens] = alt || path(t), shake = punch(CHOP, .02) + punch(STONE, .012), late = t > HOME ? Math.sin((t - HOME) * 9) * .012 * (1 - go(t, HOME, JOIN - HOME, 'sine')) : 0, push = 1 + .045 * go(t, STONE, 1.8, 'sine');
      const eye = [ex, ey - shake, ez + late], look = [lx, ly - shake, lz + late * .4], far = Math.hypot(...look.map((v, i) => v - eye[i])), low0 = [-.16, .5, -.86], full = mix([-.36, .82, -.46], [-.74, .52, -.42], go(t, 11.8, .9, 'sine'));
      return { eye, look, fov: 2 * Math.atan(Math.tan(18 * Math.PI / 180) / push) * 180 / Math.PI * (1 - .04 * go(t, PRESS, .5) * (1 - go(t, 11.4, .4))), up: [top, 1 - top * .999, roll * top], focus: t > 11.9 ? [P[0] + FLAT, 1, 0] : t > RISE && t < RUN ? [g3, .6, 0] : look, lens, light: day < 1 ? shadeOf(day) : '#FFFFFF', sun: low0.map((v, i) => mix(v, full[i], day)), centre: [clamp(ex + Math.min(far, 6), 2, 19), .5, 0] };
    };
    /* evening: the ground is #A9B7C8 instead of #DCE4EE, and everything that stands on it goes with it */
    const a = new T.Color('#A9B7C8'), z = new T.Color(C.ground), night = new T.Color(a.r / z.r, a.g / z.g, a.b / z.b), shadeOf = (u) => '#' + night.clone().lerp(new T.Color(1, 1, 1), u).getHexString();
  },
  prepare: (t, q) => S.prepare(t, q),
  draw(g) { S.draw(g); },
};
