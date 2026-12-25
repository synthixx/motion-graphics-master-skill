// "Karak": a tea timer, 13.5 s, 1080x1920, 80 BPM. One drop of tea is the icon, the dial, the cup and the full stop.
import { clamp, mix, hash, curve, spring, go, track, smooth, grid, at, disc, box, fillShadow, liquid, text, width, roll, wheels, fonts, Plate, TAU } from '/lib/film.js';
const W = 1080, H = 1920, b = grid(80), CX = 540, CY = 960, R = 241.5;                  // R = the tea's radius in the plate's first frame
const AMBER = '#CB662D', DEEP = '#A84C1B', INK = '#24170E', PAPER = '#FFFDFA', SOFT = '#7C6A5A', TRACKC = '#EFE6DA';
const F = 'Geist', cup = new Plate('/plates/cup'); let ground;

const tea = (g, x, y, r) => { const f = g.createRadialGradient(x - r * .3, y - r * .42, r * .1, x, y, r * 1.05); f.addColorStop(0, '#DE7E42'); f.addColorStop(.55, AMBER); f.addColorStop(1, DEEP); return f; };
function makeGround() {                                                                    // warm paper with window light across it, the same light as the plate
  const c = new OffscreenCanvas(W + 240, H + 240), g = c.getContext('2d'), f = g.createRadialGradient(560, 760, 100, 660, 1080, 1500); f.addColorStop(0, '#F5F0E8'); f.addColorStop(1, '#E2D7C8'); g.fillStyle = f; g.fillRect(0, 0, c.width, c.height);
  g.filter = 'blur(26px)'; g.strokeStyle = 'rgba(116,98,84,.15)'; g.lineWidth = 62; g.translate(660, 1080); g.rotate(-.5);
  for (let i = -3; i <= 3; i++) { g.beginPath(); g.moveTo(i * 620, -2200); g.lineTo(i * 620, 2200); g.moveTo(-2200, i * 860 + 160); g.lineTo(2200, i * 860 + 160); g.stroke(); } return c;
}
const paper = (g, t) => g.drawImage(ground, -120 + 70 * Math.sin(t * .22), -120 - t * 7);

/* 0-1.5: the drop pulls off the top edge, falls, hits on beat 1 and throws a crown that draws back in */
function drop(g, t) {
  const hit = b(1), y = 250 + .5 * 2525 * t * t, balls = [];
  if (t < hit) {
    const v = 2525 * t; balls.push([CX, y, 74]); for (let i = 1; i < 7; i++) balls.push([CX + Math.sin(i * 1.3 + t * 9) * 3, y - i * (26 + v * .021), 66 * (1 - i / 7.6)]);
    const up = curve.leave(t / .5); balls.push([CX, -60 - 230 * up, 250], [CX - 210, -120 - 230 * up, 190], [CX + 220, -110 - 230 * up, 200]);
    if (t < .16) balls.push([CX, mix(110, 70, t / .16), 58 * (1 - t / .17)]);              // the neck, thinning until it breaks
  } else {
    const a = t - hit, s = go(a, 0, .5, 'spread'); balls.push([CX, CY, mix(78, 176, s)]);
    for (let i = 0; i < 9; i++) { const th = i / 9 * TAU + .45 * hash(i), far = 230 + 200 * hash(i + 9), out = Math.sin(Math.PI * clamp(a / (.40 + .14 * hash(i + 3)))) ** .8, k = clamp(1.3 - a / .56);     // an arm: thin at the root, a bead at the tip
      for (const [d, r] of [[1, 34 + 20 * hash(i + 5)], [.8, 21], [.64, 24], [.47, 34], [.3, 52]]) if (r * k > 2) balls.push([CX + Math.cos(th) * far * out * d, CY + Math.sin(th) * far * out * d, r * k]);
      const th2 = th + .33, f2 = far * 1.28, r2 = (6 + 11 * hash(i + 21)) * k; if (r2 > 2) balls.push([CX + Math.cos(th2) * f2 * out, CY + Math.sin(th2) * f2 * out, r2]); }
  }
  liquid(g, balls); g.fillStyle = tea(g, CX, t < hit ? y : CY, t < hit ? 130 : 230); g.save(); if (t >= hit) { g.shadowColor = 'rgba(70,40,16,.22)'; g.shadowBlur = 40; g.shadowOffsetY = 16; } g.fill(); g.restore();
  if (t >= hit) { g.save(); g.clip(); for (const [x, y, r] of balls) if (r > 12 && r < 60 && Math.hypot(x - CX, y - CY) > 190) { const f = g.createRadialGradient(x - r * .35, y - r * .4, 0, x, y, r * 1.1); f.addColorStop(0, 'rgba(255,190,140,.55)'); f.addColorStop(.5, 'rgba(226,132,74,.25)'); f.addColorStop(1, 'rgba(168,76,27,0)'); g.fillStyle = f; disc(g, x, y, r * 1.1); g.fill(); } g.restore(); }
  if (t < hit) at(g, CX - 26, y - 22, 1, -.6, () => { g.fillStyle = 'rgba(255,240,222,.75)'; box(g, 0, 0, 17, 40, 9); g.fill(); });
}

/* 1.2-3: the splash gets a tile (an icon: the cup from above), the tile opens into the timer. Every part stays on screen and only changes size */
const tileS = (t) => spring(t - 1.2, 2.6, .74), open = (t) => spring(t - b(2), 1.75, .86), press = track([[2.66, 0], [2.76, 1, 'sine'], [3.0, 0, 'sine']]);
function timer(g, t) {
  const o = open(t), s = tileS(t), dip = 1 - .05 * track([[1.38, 0], [1.5, 1, 'sine'], [1.68, 0, 'sine']])(t), k = 1 - .012 * press(t);
  const w = mix(470, 920, o) * s, h = mix(470, 1330, o) * s, cy = mix(CY, 955, o), dr = mix(mix(176, 118, go(t, 1.2, .3, 'sine')), 196, o), tr = mix(161, 322, o), tw = mix(24, 30, o);
  at(g, CX, CY, dip * k, 0, () => { g.translate(-CX, -CY);
    if (s > .01) { box(g, CX, cy, w, h, mix(112, 104, o) * s); fillShadow(g, PAPER, { y: mix(26, 46, o), blur: mix(60, 110, o), a: .2 * clamp(s) }); }
    g.save(); if (s > .01) { box(g, CX, cy, w, h, mix(112, 104, o) * s); g.clip(); } else { g.beginPath(); g.rect(0, 0, 0, 0); g.clip(); }
    const hs = clamp(s) * (1 - curve.leave((t - 1.5) / .2)); if (hs > .01) at(g, CX, CY, hs, .72, () => { g.strokeStyle = '#E3D3BF'; g.lineWidth = 27; g.lineCap = 'round'; g.beginPath(); g.moveTo(158, -36); g.bezierCurveTo(222, -48, 222, 48, 158, 36); g.stroke(); });    // the icon's handle
    g.lineCap = 'round'; g.lineWidth = tw * clamp(s); g.strokeStyle = o < .02 ? '#E3D3BF' : mixc([227, 211, 191], [239, 230, 218], o); disc(g, CX, CY - 6 * o, tr * mix(.7, 1, clamp(s))); g.stroke();
    const p = arc(t), a1 = -Math.PI / 2 + p * TAU * .9999; if (p > .001) { g.strokeStyle = AMBER; g.beginPath(); g.arc(CX, CY - 6 * o, tr, -Math.PI / 2, a1); g.stroke(); }
    const kn = spring(t - 1.62, 3.4, .66); if (kn > .02) { disc(g, CX + Math.cos(a1) * tr, CY - 6 + Math.sin(a1) * tr, 33 * kn); fillShadow(g, '#FFF', { y: 7, blur: 20, a: .3 }); }
    for (let i = 0; i < 4; i++) { const th = -Math.PI / 2 + (i + 1) / 4 * TAU, u = spring(t - minute(i), 4, .5) * o; at(g, CX + Math.cos(th) * 404, CY - 6 + Math.sin(th) * 404, 1, 0, () => { font2(g, t > minute(i) ? AMBER : '#C9BBAA', 40 + 7 * (t > minute(i) ? 1 - Math.abs(1 - u) : 0)); g.fillText(i + 1, 0, 14); }); }
    roll(g, 'Karak', 156, 412, { size: 86, family: F, weight: 700, color: INK }, t, 1.6); roll(g, 'Strong, two sugars', 158, 478, { size: 40, family: F, weight: 500, color: SOFT, track: -.015 }, t, 1.72, 1e9, { gap: .009 });
    const bt = spring(t - 2.06, 2.4, .8); if (bt > .01) { const yy = mix(1720, 1512, bt); box(g, CX, yy, 760 - 26 * press(t), 138 - 8 * press(t), 69); g.fillStyle = press(t) > .5 ? '#3A2718' : INK; g.fill(); text(g, 'Start', CX, yy + 19, { size: 54, family: F, weight: 600, color: '#FFF8EE', align: 'center' }); }
    g.restore();
    g.fillStyle = tea(g, CX, CY - 6 * o, dr); disc(g, CX, CY - 6 * o, dr); g.fill();
  });
  const fx = track([[2.3, 1260], [2.66, 700, 'drop'], [2.84, 690], [3.02, 1240, 'leave']])(t), fy = track([[2.3, 1860], [2.66, 1524, 'drop'], [2.84, 1524], [3.02, 1700, 'leave']])(t), fr = 52 - 10 * press(t);   // a fingertip
  if (t > 2.3 && t < 3.03) { disc(g, fx, fy, fr); g.save(); g.shadowColor = 'rgba(30,18,8,.35)'; g.shadowBlur = 26; g.shadowOffsetY = 10; g.fillStyle = 'rgba(150,140,130,.62)'; g.fill(); g.restore(); g.lineWidth = 4; g.strokeStyle = 'rgba(255,255,255,.85)'; g.stroke(); }
}
const font2 = (g, c, s) => { g.font = `600 ${s}px ${F}`; g.letterSpacing = '0px'; g.fillStyle = c; g.textAlign = 'center'; };
const minute = (i) => b(2.5) + i * b(1) / 4, arc = (t) => { let p = 0; for (let i = 0; i < 4; i++) p += go(t, minute(i) - .11, .3, 'drop') / 4; return p; };    // one minute per sixteenth, coasting into the next

/* the counter: born in the dial, flies up to become the headline, runs four minutes in six beats, hands over to "Ready." */
const cnt = { y: smooth(track([[2.78, 1006], [3.5, 452, 'move']]), .05), s: smooth(track([[2.78, 138], [3.5, 330, 'move']]), .05) };
function counter(g, t) {
  if (t < 1.62 || t > 9.4) return; const secs = t < b(5) ? 60 * Math.min(4, arc(t) * 4) : 240 * (1 - curve.sine((t - b(5.5)) / (b(12) - b(5.5)))), set = t < 2.75;
  // the true seconds would pass two digits a frame and smear to grey: the last wheel turns at a quarter speed (it still leaves and lands on 0), and carries take 4 s
  const T = secs % 60, m = set ? secs / 60 : Math.floor(secs / 60) + clamp((T - 56) / 4), te = Math.floor(T / 10) + clamp((T % 10 - 6) / 4), on = (secs / 4) % 10, sz = cnt.s(t) * spring(t - 1.62, 3, .8);
  if (sz < 4) return; const col = t < 2.8 ? '#FFF6EA' : mixc([255, 246, 234], [36, 23, 14], curve.sine((t - 2.95) / .3)), out = curve.leave((t - b(12)) / .22);
  g.save(); g.beginPath(); g.rect(0, cnt.y(t) - sz * 1.0, W, sz * 1.3); g.clip(); wheels(g, [m, ':', { v: set ? 0 : te, base: 6 }, set ? 0 : on], CX, cnt.y(t) - out * sz * 1.35, { size: sz, family: F, weight: 700, color: col, align: 'center', track: -.045 }); g.restore();
}
const mixc = (a, c, u) => `rgb(${a.map((v, i) => Math.round(mix(v, c[i], clamp(u)))).join()})`;

/* 2.86: a hole opens in the flat tea and the real tea is behind it; at 10.4 it closes the same way */
const hole = (t) => t < 6 ? 1290 * go(t, 2.86, .86, 'drop') : mix(1290, R, go(t, b(14) - .1, .66, 'drop'));

const word = { size: 268, family: F, weight: 700, color: INK, track: -.05 }; let ww, dot;
function mark(g, t) {
  const L = t - b(15), push = mix(1, 1.075, clamp((t - 11) / 2.5)); at(g, CX, CY, push, 0, () => { g.translate(-CX, -CY);
    const base = 1010, x0 = CX - (ww + 100) / 2, land = b(16), dy = [...'Karak'].map((_, i) => -26 * Math.exp(-7 * Math.max(0, t - land - (4 - i) * .035)) * Math.sin(clamp((t - land - (4 - i) * .035) * 4, 0, 1) * Math.PI));
    g.font = `700 268px ${F}`; g.letterSpacing = `${-.05 * 268}px`; g.save(); g.beginPath(); g.rect(0, base - 262, W, 330); g.clip(); [...'Karak'].forEach((c, i) => { const u = go(t, 11.08 + i * .045, .5, 'start'); if (u > 0) text(g, c, x0 + dot.xs[i], base + 330 * (1 - u) + dy[i], word); }); g.restore();
    const tx = x0 + ww + 66, ty = base - 28, u = go(t, 11.12, land - 11.12, 'sine'), r = mix(R, 28, go(t, 11.0, .62, 'drop')), px = mix(CX, tx, go(t, 11.2, land - 11.2, 'move')), py = t < land ? CY - 470 * Math.sin(Math.PI * Math.min(1, u * .93)) ** 1 * (u < 1 ? 1 : 0) + (ty - CY) * u : ty;
    const q = t < land ? .26 * clamp((u - .45) * 2.4) : 0, sq = t >= land ? -.34 * Math.exp(-9 * (t - land)) * Math.cos((t - land) * 24) : q; at(g, px, py + (sq < 0 ? -sq * r : 0), [1 - sq * .8, 1 + sq], 0, () => { disc(g, 0, 0, r); g.fillStyle = tea(g, 0, 0, r); g.fill(); });
    const s = go(t, b(17), .55, 'drop'); if (s > 0) { g.beginPath(); g.arc(tx, ty, 47, -Math.PI / 2, -Math.PI / 2 + s * TAU); g.strokeStyle = AMBER; g.lineWidth = 8; g.lineCap = 'round'; g.stroke(); }
    roll(g, 'Chai, on time.', CX, 1156, { size: 70, family: F, weight: 500, color: SOFT, align: 'center', track: -.02 }, t, b(16.5), 1e9, { gap: .018 });
  });
}

export default {
  w: W, h: H, fps: 30, dur: b(18), plates: [cup],
  marks: [0, .4, .8, .93, 1.3, 1.55, 1.9, 2.3, 2.76, 3.05, 3.25, 3.6, 4.6, 6, 6.8, 8, 9.1, 9.4, 10.3, 10.7, 11.05, 11.4, 11.8, 12.05, 12.6, 13.4],
  async load() { await fonts({ [F]: '/fonts/Geist-VF.ttf' }); ground = makeGround(); const g = new OffscreenCanvas(8, 8).getContext('2d'); ww = width(g, 'Karak', word); dot = { xs: [...'Karak'].map((_, i) => width(g, 'Karak'.slice(0, i), word)) }; await cup.load(); },
  prepare: (t) => t > 2.8 && t < 11.3 ? cup.ready(t, 99) : null,
  draw(g, t) {
    if (t < 3.8 || t > 10.3) paper(g, t);
    if (t < 1.2) drop(g, t);
    if (t > b(1) - .02 && t < 2) { roll(g, 'Good chai', CX, 470, { size: 138, family: F, weight: 700, color: INK, align: 'center', track: -.045 }, t, b(1), 1.46); roll(g, 'takes minutes.', CX, 606, { size: 138, family: F, weight: 700, color: AMBER, align: 'center', track: -.045 }, t, b(1) + .16, 1.46, { gap: .016 }); }
    if (t >= 1.2 && t < 3.8) timer(g, t);
    if (t > 2.86 && t < 11.0) {
      const r = hole(t); g.save(); if (r < 1280) { disc(g, CX, CY, r); g.clip(); } cup.draw(g, t, W, H); g.restore();
      if (r < 1280 && t < 6) { g.lineWidth = mix(10, 34, clamp(r / 500)); g.strokeStyle = AMBER; disc(g, CX, CY, r); g.stroke(); }
    }
    counter(g, t);
    if (t > 8.9) roll(g, 'Ready.', CX, 452, { size: 270, family: F, weight: 700, color: INK, align: 'center', track: -.05 }, t, b(12) + .06, 10.12, { gap: .03 });
    if (t > 10.8 && t < 11.0) { const r = R * 1.004 * go(t, 10.8, .2, 'sine'); disc(g, CX, CY, r); g.fillStyle = tea(g, CX, CY, R); g.fill(); }
    if (t >= 11.0) mark(g, t);
  },
};
