// grounds.js: six light surfaces a film can stand on. Make one in load(): const G = ground('cloth', W, H); then in draw(): g.drawImage(G, -PAD, -PAD).
// Each is drawn once, PAD px larger than the frame on every side (room for a camera or a shake), seeded, with one light from the upper left.
import { hash, mix, TAU } from './film.js';
export const PAD = 120;
/** what a stranger would call it, and its own colour; tint: '#rrggbb' changes the colour, never the material */
export const GROUNDS = { paper: '#F6F2E8', cloth: '#D3DDD2', tin: '#D5DDE6', plaster: '#F0DFD6', board: '#EACFA4', daylight: '#E9EEF4' };

const dice = (seed) => { let i = seed * 977; return () => hash(i++ % 90001); };
/** soft uneven tone: a tiny random picture blown up. cell = size of a patch in px */
const mottle = (g, w, h, r, cell, a, [sx, sy] = [1, 1]) => { const nx = Math.max(2, Math.ceil(w / cell / sx)), ny = Math.max(2, Math.ceil(h / cell / sy)), c = new OffscreenCanvas(nx, ny), q = c.getContext('2d'), d = q.createImageData(nx, ny);
  for (let i = 0; i < d.data.length; i += 4) { const v = r(); d.data[i] = d.data[i + 1] = d.data[i + 2] = v < .5 ? 40 : 255; d.data[i + 3] = Math.abs(v - .5) * 2 * a * 255; } q.putImageData(d, 0, 0); g.imageSmoothingQuality = 'high'; g.drawImage(c, 0, 0, w, h); };
const line = (g, pts, w, color) => { g.lineWidth = w; g.strokeStyle = color; g.beginPath(); pts.forEach((p, i) => i ? g.lineTo(...p) : g.moveTo(...p)); g.stroke(); };
const dark = (a) => `rgba(54,40,30,${a})`, lit = (a) => `rgba(255,255,255,${a})`;
/** an edge or a groove in relief: lit on one lip, shaded on the other, as the upper-left light would do it */
const ridge = (g, pts, w, a) => { line(g, pts.map(([x, y]) => [x + w * .6, y + w * .6]), w, dark(a)); line(g, pts.map(([x, y]) => [x - w * .6, y - w * .6]), w, lit(a * 2.4)); };

const DRAW = {
  // a big sheet that was folded in four and opened again
  paper(g, w, h, u, r) { mottle(g, w, h, r, 9 * u, .035); mottle(g, w, h, r, 130 * u, .05);
    for (let i = 0; i < 1500; i++) { const x = r() * w, y = r() * h, a = r() * TAU, l = (8 + 30 * r()) * u, b = a + (r() - .5) * 1.6; g.lineCap = 'round'; g.lineWidth = (.7 + .8 * r()) * u; g.strokeStyle = r() < .5 ? dark(.04 + .05 * r()) : lit(.6); g.beginPath(); g.moveTo(x, y); g.quadraticCurveTo(x + Math.cos(a) * l, y + Math.sin(a) * l, x + (Math.cos(a) + Math.cos(b)) * l, y + (Math.sin(a) + Math.sin(b)) * l); g.stroke(); }
    const fold = (vert, at) => { const L = vert ? w : h, span = 230 * u, f = vert ? g.createLinearGradient(at - span, 0, at + span, 0) : g.createLinearGradient(0, at - span, 0, at + span); f.addColorStop(0, dark(0)); f.addColorStop(.495, dark(.1)); f.addColorStop(.505, lit(.6)); f.addColorStop(1, lit(0)); g.fillStyle = f; vert ? g.fillRect(at - span, 0, 2 * span, h) : g.fillRect(0, at - span, w, 2 * span);
      const p = Array.from({ length: 60 }, (_, i) => { const s = i / 59 * (vert ? h : w), o = at + (r() - .5) * 2.4 * u; return vert ? [o, s] : [s, o]; }); ridge(g, p, 1.6 * u, .16); };
    fold(true, w * .52); fold(false, h * .47); },
  // linen: threads over and under, some thicker, and three slow folds
  cloth(g, w, h, u, r) { const s = 5.2 * u; for (const vert of [0, 1]) for (let p = 0, i = 0; p < (vert ? w : h); p += s, i++) { const k = r(), L = vert ? h : w; for (let q = 0; q < L; q += 260 * u) { const e = Math.min(L, q + 260 * u), o = p + (r() - .5) * 1.3 * u; line(g, vert ? [[o, q], [o, e]] : [[q, o], [e, o]], s * (.3 + .32 * k), (i + vert) % 2 ? lit(.2 + .3 * k) : dark(.05 + .07 * k)); } }
    mottle(g, w, h, r, 7 * u, .05); mottle(g, w, h, r, 60 * u, .035);
    g.save(); g.filter = `blur(${34 * u}px)`; for (const [x, lean, wide, a] of [[.12, .2, 62, .3], [.5, .13, 84, .24], [.9, .22, 70, .3]]) for (const [o, c] of [[-1, lit(a * 1.9)], [1, dark(a)]]) { const X = w * x + o * wide * .55 * u, dx = h * lean; g.lineWidth = wide * u; g.strokeStyle = c; g.beginPath(); g.moveTo(X + dx, -80); g.bezierCurveTo(X + dx * .1, h * .3, X + dx * .6, h * .65, X - dx, h + 80); g.stroke(); } g.restore(); },
  // brushed sheet metal: fine strokes along one way, a broad shine, seams with rivets
  tin(g, w, h, u, r) { for (let i = 0; i < 9000; i++) { const y = r() * h, x = (r() * 1.4 - .4) * w, l = (120 + 700 * r()) * u; line(g, [[x, y], [x + l, y]], (.6 + 1.3 * r()) * u, r() < .5 ? lit(.05 + .22 * r()) : dark(.02 + .06 * r())); }
    const f = g.createLinearGradient(0, 0, w, h * .4); for (const [p, a] of [[0, 0], [.2, .1], [.34, .62], [.44, .16], [.62, 0], [.8, .3], [.9, 0]]) f.addColorStop(p, lit(a)); g.fillStyle = f; g.fillRect(0, 0, w, h);
    const long = Math.max(w, h), step = 760 * u; for (let k = 0; k * step < long; k++) { const p = (k + .32) * step, V = w > h, a = V ? [p, 0] : [0, p], b = V ? [p, h] : [w, p]; line(g, [a, b], 9 * u, dark(.05)); ridge(g, [a, b], 2.6 * u, .3);
      for (let q = 60 * u; q < (V ? h : w); q += 148 * u) { const [x, y] = V ? [p - 34 * u, q] : [q, p - 34 * u], R = 11 * u; const s = g.createRadialGradient(x + R * .5, y + R * .6, 0, x + R * .5, y + R * .6, R * 2); s.addColorStop(0, dark(.4)); s.addColorStop(1, dark(0)); g.fillStyle = s; g.fillRect(x - 3 * R, y - 3 * R, 6 * R, 6 * R); const d = g.createRadialGradient(x - R * .4, y - R * .4, 0, x, y, R); d.addColorStop(0, '#FFFFFF'); d.addColorStop(.6, '#D9E0E7'); d.addColorStop(1, '#A9B3BE'); g.fillStyle = d; g.beginPath(); g.arc(x, y, R, 0, TAU); g.fill(); } } },
  // a hand-trowelled wall: overlapping arcs with a lit lip
  plaster(g, w, h, u, r) { mottle(g, w, h, r, 190 * u, .09); for (let i = 0; i < 300; i++) { const x = r() * w, y = r() * h, R = (260 + 420 * r()) * u, a = r() * TAU, s = .35 + r() * .5, wide = (90 + 130 * r()) * u, up = r() < .55, n = 14; g.lineCap = 'butt';
      for (let k = 0; k < n; k++) { g.lineWidth = wide / n + 1; g.strokeStyle = up ? lit(.2 * (1 - k / n) ** 1.5) : dark(.05 * (1 - k / n) ** 1.5); g.beginPath(); g.arc(x, y, R + k * wide / n, a + .1 * k / n, a + s * (1 - .2 * k / n)); g.stroke(); }
      if (r() < .16) ridge(g, Array.from({ length: 16 }, (_, k) => { const b = a + s * (.1 + .7 * k / 15); return [x + Math.cos(b) * R, y + Math.sin(b) * R]; }), (.7 + .8 * r()) * u, .06); }
    for (let i = 0; i < 170; i++) { const x = r() * w, y = r() * h, q = (1.5 + 4 * r()) * u; g.fillStyle = lit(.7); g.beginPath(); g.ellipse(x + u, y + u, q, q * .7, r() * 3, 0, TAU); g.fill(); g.fillStyle = dark(.12 + .14 * r()); g.beginPath(); g.ellipse(x, y, q, q * .7, r() * 3, 0, TAU); g.fill(); } mottle(g, w, h, r, 5 * u, .045); },
  // pale planks side by side, each with its own grain and shade
  board(g, w, h, u, r) { const V = h >= w, L = V ? h : w, S = V ? w : h, pw = 236 * u; g.save(); if (!V) g.transform(0, 1, 1, 0, 0, 0);
    for (let p = -pw * .4, i = 0; p < S; p += pw, i++) { g.save(); g.beginPath(); g.rect(p, 0, pw, L); g.clip(); const k = r(); g.fillStyle = k < .5 ? dark(.07 * (1 - 2 * k)) : lit(.4 * (2 * k - 1)); g.fillRect(p, 0, pw, L);
      const kn = [[p + pw * (.25 + .5 * r()), L * (.1 + .35 * r()), 15 + 14 * r()], [p + pw * (.25 + .5 * r()), L * (.6 + .35 * r()), r() < .5 ? 0 : 14 + 10 * r()]], ph = r() * 9, bow = (14 + 26 * r()) * u;
      for (let j = 0; j < 46; j++) { const x0 = p + (j + r() * .8) / 46 * pw, pts = []; for (let y = -20; y < L + 60 * u; y += 26 * u) { let x = x0 + Math.sin(y / (L * .3) + ph) * bow * (.4 + .6 * j / 46) + Math.sin(y / (90 * u) + ph + j * .2) * 1.6 * u; for (const [kx, ky, kr] of kn) if (kr) { const dy = (y - ky) / (kr * 4.2 * u), dx = x - kx; x += Math.sign(dx || 1) * kr * 1.5 * u * Math.exp(-dy * dy) * Math.exp(-Math.abs(dx) / (70 * u)); } pts.push([x, y]); }
        const q = r(); g.lineJoin = 'round'; line(g, pts, (.8 + 2.6 * q * q) * u, `rgba(150,96,44,${.1 + .2 * r()})`); }
      for (const [kx, ky, kr] of kn) for (let n = 5; n > 0 && kr; n--) { g.strokeStyle = `rgba(122,72,30,${.16 + .06 * (5 - n)})`; g.lineWidth = 2.2 * u; g.beginPath(); g.ellipse(kx, ky, kr * u * n / 5, kr * 1.5 * u * n / 5, 0, 0, TAU); g.stroke(); if (n === 1) { g.fillStyle = 'rgba(112,66,28,.5)'; g.fill(); } }
      g.restore(); line(g, [[p, 0], [p, L]], 5 * u, 'rgba(88,54,26,.5)'); line(g, [[p + 4.5 * u, 0], [p + 4.5 * u, L]], 2.6 * u, lit(.5)); } g.restore(); },
  // sun through a window on a painted wall, with leaves outside; crisp where the bars are near, soft where the leaves are far
  daylight(g, w, h, u, r) { mottle(g, w, h, r, 6 * u, .03); g.fillStyle = 'rgba(92,116,150,.13)'; g.fillRect(0, 0, w, h); const c = new OffscreenCanvas(w, h), q = c.getContext('2d'); q.save(); q.transform(1, .34, -.2, 1, w * .16, -h * .06); q.filter = `blur(${5 * u}px)`; q.fillStyle = '#FFFBEF';
    const cw = 330 * u, ch = 420 * u; for (let i = 0; i < 3; i++) for (let j = 0; j < Math.ceil(h / ch) - (h > w ? 1 : 0); j++) q.fillRect(w * .04 + i * (cw + 30 * u), h * .08 + j * (ch + 30 * u), cw, ch); q.restore();
    q.globalCompositeOperation = 'destination-out'; q.filter = `blur(${9 * u}px)`; for (let b = 0; b < 5; b++) { let x = w * (.62 + .5 * r()), y = -20 + h * .16 * b, a = 2.2 + .7 * r(); for (let k = 0; k < 15; k++) { x += Math.cos(a) * 46 * u; y += Math.sin(a) * 46 * u; a += (r() - .5) * .3; for (const s of [-1, 1]) { q.save(); q.translate(x, y); q.rotate(a + s * (.75 + .4 * r())); q.fillStyle = `rgba(0,0,0,${.5 + .35 * r()})`; q.beginPath(); q.ellipse(48 * u, 0, (40 + 26 * r()) * u, (13 + 8 * r()) * u, 0, 0, TAU); q.fill(); q.restore(); } } }
    g.globalAlpha = .92; g.drawImage(c, 0, 0); g.globalAlpha = 1; },
};
export const ground = (name, W, H, { tint, seed = 1 } = {}) => { if (!DRAW[name]) throw new Error(`no ground "${name}": ${Object.keys(GROUNDS).join(', ')}`);
  const w = W + 2 * PAD, h = H + 2 * PAD, c = new OffscreenCanvas(w, h), g = c.getContext('2d'); g.fillStyle = tint || GROUNDS[name]; g.fillRect(0, 0, w, h); DRAW[name](g, w, h, Math.min(W, H) / 1080, dice(seed));
  const l = g.createLinearGradient(0, 0, w, h); l.addColorStop(0, lit(.34)); l.addColorStop(.45, lit(0)); l.addColorStop(.55, dark(0)); l.addColorStop(1, dark(.1)); g.fillStyle = l; g.fillRect(0, 0, w, h); return c; };
