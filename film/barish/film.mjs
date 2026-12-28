// "Barish", 12 s, 1080x1920, 80 BPM. One umbrella: app icon, eight ribs, the real one in the lane, a dot on the way home, the dot of the name.
// Mixed film: one 3D shot (3.75-6.05, plate_lane.py), the rest 2D. The flat umbrella is drawn from the real one's own shape and camera, so they meet exactly.
import { clamp, mix, hash, curve, spring, go, track, smooth, grid, at, box, disc, fillShadow, text, width, roll, wheels, typed, keysOf, fonts, Plate, TAU } from '/lib/film.js';
import * as P from '/lib/parts.js';
const W = 1080, H = 1920, CX = 540, b = grid(80), INK = '#16191D', SOFT = '#6C747C', YEL = '#F2B01E', RED = '#D8432F', F = 'Geist', T0 = 3.75, T1 = 6.05;
const lane = new Plate('/plates/lane'); let who, sky, wn, wi, wb;

/* ---------- the umbrella: the canopy of plate_lane.py in numbers; `to` says where a point of it lands in the frame ---------- */
const Z = (u) => 25 * Math.cos(1.42 * u) - 25 * Math.cos(1.42), rib = (k, u) => { const a = k / 8 * TAU; return [52 * u * Math.cos(a), 52 * u * Math.sin(a), Z(u)]; }, rim = (k, f) => { const a = (k + f) / 8 * TAU, r = 52 * (1 - .085 * Math.sin(Math.PI * f)); return [r * Math.cos(a), r * Math.sin(a), -.6 * Math.sin(Math.PI * f)]; };
const above = (x, y, r, turn = 0) => ([a, c]) => { const s = r / 52, q = Math.cos(turn), w = Math.sin(turn); return [x + s * (a * q - c * w), y - s * (a * w + c * q)]; };
const real = (t) => { const tt = clamp(t, 0, 2.29), i = Math.min(who.n - .001, tt * who.fps), j = Math.floor(i), u = i - j, h = [0, 1, 2].map((q) => mix(who.hips[j][q], who.hips[j + 1][q], u) * 100), L = [4 - h[0] + 3, 10 - h[1] - 20, h[2] + 56], D = Math.PI / 180;      // umb_at() in the plate
  const [rx, ry, rz] = [(52 + 2 * Math.sin(tt * 5)) * D, (-8 + 2 * Math.sin(tt * 6.1)) * D, (14 + 5 * Math.sin(tt * 1.3)) * D], [cx, sx, cy, sy, cz, sz] = [Math.cos(rx), Math.sin(rx), Math.cos(ry), Math.sin(ry), Math.cos(rz), Math.sin(rz)];
  return ([x, y, z]) => { const y1 = y * cx - z * sx, z1 = y * sx + z * cx, x2 = x * cy + z1 * sy, z2 = -x * sy + z1 * cy; return lane.project([L[0] + x2 * cz - y1 * sz, L[1] + x2 * sz + y1 * cz, L[2] + z2], tt, W, H); }; };
const blendTo = (A, B, u) => (p) => { const a = A(p), c = B(p); return [mix(a[0], c[0], u), mix(a[1], c[1], u)]; };
const outline = (g, to) => { g.beginPath(); for (let k = 0; k < 8; k++) for (let i = 0; i < 6; i++) g.lineTo(...to(rim(k, i / 6))); g.closePath(); };
function umbrella(g, to, { open = 1, shadow = 0, light = 2.3 } = {}) { const T = (k, f, u) => to(f === 0 || u < 1 ? rib(k + f, u * open) : rim(k, f).map((v) => v * open));
  if (shadow) { g.save(); outline(g, (p) => to(p.map((v) => v * open))); g.shadowColor = `rgba(40,48,58,${.34 * shadow})`; g.shadowBlur = 60 * shadow * g.getTransform().a; g.shadowOffsetY = 34 * shadow * g.getTransform().a; g.fillStyle = YEL; g.fill(); g.restore(); }
  for (let k = 0; k < 8; k++) { const d = .5 + .5 * Math.cos((k + .5) / 8 * TAU - light), c0 = P.blend('#DE9512', '#FFCB4F', d), c1 = P.blend('#C98309', '#F6B52B', d), a = to([0, 0, Z(0)]), e = to(rim(k, .5).map((v) => v * open)), f = g.createLinearGradient(...a.slice(0, 2), ...e.slice(0, 2)); f.addColorStop(0, c0); f.addColorStop(1, c1);
    g.beginPath(); g.moveTo(...a.slice(0, 2)); for (let i = 1; i <= 7; i++) g.lineTo(...T(k, 0, i / 7).slice(0, 2)); for (let i = 1; i < 6; i++) g.lineTo(...to(rim(k, i / 6).map((v) => v * open)).slice(0, 2)); for (let i = 7; i >= 1; i--) g.lineTo(...T(k + 1, 0, i / 7).slice(0, 2)); g.closePath(); g.fillStyle = f; g.fill(); g.strokeStyle = f; g.lineWidth = 1; g.stroke(); }
  const [ax, ay] = to([0, 0, Z(0)]), [ex, ey] = to(rim(0, 0)), R = Math.hypot(ex - ax, ey - ay); g.lineCap = 'round'; for (let k = 0; k < 8; k++) { g.beginPath(); g.moveTo(ax, ay); for (let i = 1; i <= 7; i++) g.lineTo(...T(k, 0, i / 7).slice(0, 2)); g.strokeStyle = 'rgba(140,86,4,.38)'; g.lineWidth = Math.max(1.2, R * .012); g.stroke(); } disc(g, ax, ay, Math.max(2, R * .045)); g.fillStyle = '#8A5A30'; g.fill(); }

/* ---------- ground, rain ---------- */
const paper = (g, t) => { g.fillStyle = sky; g.fillRect(-300, -300, W + 600, H + 600); };
const rain = (g, t, a, n = 90) => { if (a <= 0) return; g.lineCap = 'round'; for (let i = 0; i < n * a; i++) { const sp = 2300 + 900 * hash(i), y = ((hash(i + 40) * 2300 + t * sp) % 2300) - 200, x = hash(i + 90) * 1160 - 40 - y * .04; g.strokeStyle = `rgba(120,138,156,${.18 + .3 * hash(i + 7)})`; g.lineWidth = 2 + 2 * hash(i + 3); g.beginPath(); g.moveTo(x, y); g.lineTo(x - 3, y + 54 + 40 * hash(i + 5)); g.stroke(); } };
const spots = (g, t, from, n, box_ = [0, 0, W, H], per = .8) => { for (let i = 0; i < n; i++) { const p = per * (.7 + .6 * hash(i)), q = t - from - hash(i + 11) * 1.1; if (q < 0) continue; const k = Math.floor(q / p), u = (q % p) / p, x = box_[0] + box_[2] * hash(i * 3 + k * 17), y = box_[1] + box_[3] * hash(i * 5 + k * 29); g.strokeStyle = `rgba(104,124,144,${.5 * (1 - u) ** 1.5})`; g.lineWidth = 4 * (1 - u) + 1; g.beginPath(); g.ellipse(x, y, 8 + 44 * curve.start(u), 5 + 26 * curve.start(u), 0, 0, TAU); g.stroke(); } };

/* ---------- 0-1.95: the phone knows before the sky does ---------- */
const card = (t) => ({ y: mix(-240, 830, spring(t + .20, 1.9, .74)), k: 1 + .03 * go(t, 0, 1.9, 'sine') }), icon0 = [212, 830];
function warn(g, t) { const c = card(t), off = curve.leave((t - 1.80) / .26); at(g, CX, 960, c.k, 0, () => { g.translate(-CX, -960); at(g, 0, -900 * off, 1, 0, () => {
    const u = spring(t - .62, 2.2, .76); if (u > .01) { box(g, CX, mix(c.y, c.y + 262, u), 900 - 40 * (1 - u), 200, 62); fillShadow(g, '#FFFFFF', { y: 20, blur: 60, a: .12, tint: '40,52,66' }); if (u > .5) { box(g, 200, c.y + 262, 112, 112, 30); g.fillStyle = '#2F6FEB'; g.fill(); P.icon(g, 'bell', 200, c.y + 262, 62, '#FFF', { w: 2.1 }); text(g, 'School', 288, c.y + 244, { size: 36, family: F, weight: 500, color: SOFT }); text(g, 'Chhutti 5 minute mein', 288, c.y + 294, { size: 52, family: F, weight: 650, color: INK, track: -.035 }); } }
    box(g, CX, c.y, 940, 262, 78); fillShadow(g, '#FFFFFF', { y: 34, blur: 90, a: .2, tint: '40,52,66' }); box(g, icon0[0], c.y, 168, 168, 44); g.fillStyle = '#EAF0F5'; g.fill();
    text(g, 'Barish', 330, c.y - 26, { size: 38, family: F, weight: 500, color: SOFT }); text(g, 'abhi', 962, c.y - 26, { size: 34, family: F, weight: 500, color: '#9AA2AA', align: 'right' });
    text(g, 'Baarish', 330, c.y + 42, { size: 62, family: F, weight: 700, color: INK, track: -.04 }); wheels(g, [track([[.75, 5], [1.05, 4, 'drop']])(t)], 330 + wb + 26, c.y + 42, { size: 62, family: F, weight: 700, color: '#C98309' }); text(g, 'minute mein', 330 + wb + 74, c.y + 42, { size: 62, family: F, weight: 700, color: INK, track: -.04 }); }); }); }

/* ---------- 1.88-3.75: Ali has no umbrella; ours opens ---------- */
const NEED = { size: 150, family: F, weight: 700, color: INK, align: 'center', track: -.055 };
function need(g, t) { roll(g, 'Ali ke paas', CX, 470, NEED, t, 1.98, 3.42, { gap: .018 }); roll(g, 'chhatri nahi.', CX, 628, NEED, t, 2.18, 3.46, { gap: .018 }); }
/** where the umbrella is, as a mapping, at any time outside the lane */
const flat = (t) => { const c = card(t), k = c.k, x0 = CX + (icon0[0] - CX) * k, y0 = 960 + (c.y - 960) * k;
  if (t < 3.3) { const u = go(t, 1.72, .62, 'drop'), bump = [2.62, 2.95, 3.2].reduce((s, a) => s + (t > a ? Math.exp(-9 * (t - a)) * Math.sin((t - a) * 34) : 0), 0); return above(mix(x0, CX, u), mix(y0, 1180, u) - 130 * Math.sin(Math.PI * u), mix(62, 372, spring(t - 1.78, 2.1, .7)) * k * (1 - .035 * bump), .2 + 1.2 * u + .10 * (t - 1.7)); }
  return above(CX, 1180, 372 * k, 1.4 + .16); };

/* ---------- 6.05-8.3: the way home, from above ---------- */
const WAY = [[190, 1560], [190, 1010], [560, 1010], [560, 560], [778, 560]], segs = WAY.slice(1).map((p, i) => Math.hypot(p[0] - WAY[i][0], p[1] - WAY[i][1])), LEN = segs.reduce((a, c) => a + c, 0), along = (u) => { let d = clamp(u) * LEN, i = 0; while (i < segs.length - 1 && d > segs[i]) d -= segs[i++]; const k = d / segs[i]; return [mix(WAY[i][0], WAY[i + 1][0], k), mix(WAY[i][1], WAY[i + 1][1], k), Math.atan2(WAY[i + 1][1] - WAY[i][1], WAY[i + 1][0] - WAY[i][0])]; };
const s0 = .30, out = track([[6.35, s0], [7.10, 1, 'move'], [7.42, 1], [8.75, .02, 'move']]), soft = smooth((t) => along(out(t)).slice(0, 2), .10);
const roofs = [[-420, 560, 532, 760], [-420, 1350, 532, 700], [268, 1088, 420, 400], [268, 1520, 420, 520], [728, 1088, 560, 480], [728, 1610, 560, 420], [-420, -80, 900, 580], [140, 540, 342, 392], [638, 640, 600, 292], [520, -60, 760, 540]], tones = ['#EED5B2', '#D5E2DE', '#EBC7AC', '#E9E2CF', '#CFDDE3', '#EFD9AC', '#E8DDCB', '#E3C6AF', '#D9E4DD', '#EED2B4'];
function town(g, t) { g.fillStyle = '#A7AFB5'; g.fillRect(-900, -900, 3000, 3900); g.strokeStyle = 'rgba(255,255,255,.35)'; g.lineWidth = 2; for (let i = -6; i < 40; i++) { g.beginPath(); g.moveTo(-400, i * 58); g.lineTo(1500, i * 58); g.stroke(); for (let j = -4; j < 18; j++) { g.beginPath(); g.moveTo(j * 92 + (i % 2) * 46, i * 58); g.lineTo(j * 92 + (i % 2) * 46, i * 58 + 58); g.stroke(); } }
  for (const [x, y, rx] of [[204, 1330, 46], [350, 1022, 80], [566, 800, 40], [690, 572, 60]]) { g.beginPath(); g.ellipse(x, y, rx, rx * .6, .2, 0, TAU); g.fillStyle = 'rgba(232,240,246,.75)'; g.fill(); } spots(g, t, 5.4, 46, [40, 380, 900, 1300], .7);
  // steps: hers going, hers and his coming back
  const step = (d, side, small, back) => { const [x, y, a] = along(d / LEN), o = side * (small ? 13 : 17) + (back ? (small ? 34 : -20) : 0); at(g, x - Math.sin(a) * o, y + Math.cos(a) * o, 1, a, () => { g.beginPath(); g.ellipse(0, 0, small ? 10 : 15, small ? 5 : 7, 0, 0, TAU); g.fillStyle = back ? 'rgba(58,70,82,.62)' : 'rgba(58,70,82,.34)'; g.fill(); }); }, u = out(t);
  for (let d = s0 * LEN + 10, i = 0; d < LEN - 70; d += 46, i++) if ((t < 7.2 ? u * LEN : LEN) > d) step(d, i % 2 ? 1 : -1, false, false); if (t > 7.42) { for (let d = LEN - 70, i = 0; d > 10; d -= 46, i++) if (u * LEN < d) step(d, i % 2 ? 1 : -1, false, true); for (let d = LEN - 70, i = 0; d > 10; d -= 31, i++) if (u * LEN < d) step(d, i % 2 ? 1 : -1, true, true); }
  roofs.forEach(([x, y, w, h], i) => { box(g, x + w / 2, y + h / 2, w, h, 16); g.save(); g.shadowColor = 'rgba(40,50,62,.42)'; g.shadowBlur = 34 * g.getTransform().a; g.shadowOffsetY = 20 * g.getTransform().a; g.fillStyle = tones[i]; g.fill(); g.restore(); box(g, x + w / 2, y + h / 2, w - 26, h - 26, 8); g.strokeStyle = 'rgba(90,76,60,.16)'; g.lineWidth = 5; g.stroke(); });
  roofs.forEach((r, i) => life(g, r, i, t));
  box(g, 118, 1560, 46, 104, 10); fillShadow(g, '#2E7F86', { y: 8, blur: 16, a: .3 });                                                                   // home: the teal door's awning
  const lift = go(t, 7.06, .3, 'drop'), bx = mix(846, 800, go(t, 7.12, .3, 'move')); if (t < 7.5) { box(g, bx, 566, 62, 74, 18); fillShadow(g, RED, { y: 8, blur: 18, a: .36 }); box(g, bx, 584, 42, 26, 8); g.fillStyle = '#B9321F'; g.fill(); disc(g, bx, 520, 17); g.fillStyle = '#2B211C'; g.fill(); }
  box(g, 982, 552, 210, 190, 10); g.save(); g.globalAlpha = 1; fillShadow(g, '#AEB6BB', { y: 16, blur: 30, a: .4, tint: '30,40,50' }); g.restore(); g.strokeStyle = 'rgba(80,92,102,.5)'; g.lineWidth = 6; for (let i = 0; i < 9; i++) { g.beginPath(); g.moveTo(890 + i * 23, 462); g.lineTo(890 + i * 23, 642); g.stroke(); } }
/** what lives on a roof: water tanks, a charpai, washing, plants, a hatch */
function life(g, [x, y, w, h], i, t) { const put = (fn, k) => at(g, x + 60 + (w - 120) * hash(i * 7 + k * 3), y + 60 + (h - 120) * hash(i * 11 + k * 5), 1, 0, fn), sh = (c, a = .32) => fillShadow(g, c, { y: 9, blur: 16, a, tint: '40,46,56' });
  put(() => { disc(g, 0, 0, 34); sh('#3F6F9C', .45); disc(g, 0, 0, 25); g.fillStyle = '#5688B6'; g.fill(); disc(g, 0, 0, 9); g.fillStyle = '#2E5577'; g.fill(); }, 1);
  put(() => { box(g, 0, 0, 62, 112, 8); sh('#A9743F'); g.strokeStyle = '#E9D3AE'; g.lineWidth = 5; for (let q = -20; q <= 20; q += 10) { g.beginPath(); g.moveTo(q, -46); g.lineTo(q, 46); g.stroke(); } }, 2);
  if (w > 380) put(() => { g.strokeStyle = 'rgba(60,66,74,.7)'; g.lineWidth = 3; g.beginPath(); g.moveTo(-110, 0); g.lineTo(110, 0); g.stroke(); ['#D8432F', '#FFFFFF', '#2E7F86', '#E9C24B', '#C7D6E4'].forEach((c, q) => { box(g, -84 + q * 42, 4 * Math.sin(t * 5 + q), 32, 15, 4); sh(c, .25); }); }, 3);
  put(() => { for (let q = 0; q < 6; q++) { const a = q * 1.05; disc(g, Math.cos(a) * 17, Math.sin(a) * 17, 15); g.fillStyle = q % 2 ? '#5F9150' : '#7BAA62'; g.fill(); } }, 4); put(() => { for (let q = 0; q < 6; q++) { const a = q * 1.05; disc(g, Math.cos(a) * 13, Math.sin(a) * 13, 12); g.fillStyle = q % 2 ? '#6B9C55' : '#8BB670'; g.fill(); } }, 6);
  put(() => { box(g, 0, 0, 78, 78, 6); sh('#8C97A0'); box(g, 0, 0, 58, 58, 4); g.fillStyle = '#C4D3DD'; g.fill(); }, 5); }
const camT = track([[6.05, 1.5], [6.7, 1.42, 'move'], [7.3, 1.95, 'move'], [8.2, 1.5, 'move'], [8.72, 2.6, 'leave']], { log: true });
const seen = (t) => { const [x, y] = soft(t), z = camT(t), [a, c] = along(out(t)); return [CX + z * (a - x), 900 + z * (c - y), z]; };
const map = (g, t) => { const [x, y] = soft(t), z = camT(t); at(g, CX, 900, z, 0, () => { g.translate(-x, -y); town(g, t); }); };
const walk = (t) => { const [x, y, z] = seen(t), hop = spring(t - 7.14, 3, .45), r = (60 + 12 * (t > 7.14 ? hop : 0)) * z; return above(x, y, r, 1.2 + 3.2 * out(t) + (t > 7.42 ? (t - 7.42) * .5 : 0)); };

/* ---------- 8.55-9.9: the question ---------- */
const Q = 'Ammi, aap ko kaise pata chala?', KQ = keysOf(Q, 8.94, 50, 4);
function ask(g, t) { const u = spring(t - 8.78, 2.2, .72), v = curve.leave((t - 9.86) / .24); if (u < .01 || v >= 1) return; at(g, CX, 1010 - 1300 * v, 1, 0, () => { box(g, 0, 0, 920 * u, 330 * u, 96 * u); fillShadow(g, '#FFFFFF', { y: 32, blur: 90, a: .18, tint: '40,52,66' }); if (u > .9) { disc(g, -372, -196, 44); fillShadow(g, RED, { y: 8, blur: 20, a: .25 }); text(g, 'A', -372, -178, { size: 50, family: F, weight: 700, color: '#FFF', align: 'center' }); text(g, 'Ali', -312, -180, { size: 46, family: F, weight: 600, color: INK }); const o = { size: 78, family: F, weight: 650, color: INK, track: -.045 }, n = 'Ammi, aap ko '.length; typed(g, Q.slice(0, n), -388, -22, o, t, KQ.slice(0, n), { caret: t < KQ[n] ? '#C98309' : null }); if (t >= KQ[n]) typed(g, Q.slice(n), -388, 76, o, t, KQ.slice(n), { caret: '#C98309' }); } }); }

/* ---------- 9.75-12: the name ---------- */
const N = { size: 300, family: F, weight: 700, color: INK, track: -.06 }, X0 = () => CX - wn / 2, dotAt = () => [X0() + wi, 1010 - 268];
function name(g, t) { roll(g, 'Bar\u0131sh', X0(), 1010, N, t, 10.10, 1e9, { gap: .034 }); roll(g, '4 minute pehle bata deti hai.', CX, 1146, { size: 62, family: F, weight: 550, color: SOFT, align: 'center', track: -.025 }, t, 10.86, 1e9, { gap: .011 }); }
const last = (t) => { const d = dotAt(), u = go(t, 9.94, .56, 'move'), land = b(14), dz = t > land ? Math.exp(-8 * (t - land)) * Math.sin((t - land) * 26) : 0, tap = t > 11.42 ? Math.exp(-8 * (t - 11.42)) * Math.sin((t - 11.42) * 30) : 0; return above(mix(CX, d[0], u), mix(560, d[1], u) - 330 * Math.sin(Math.PI * u) * (u < 1 ? 1 : 0), mix(150, 60, u) * (1 - .16 * dz - .2 * tap), 4.2 + 5 * u + .25 * (t - 9.94)); };

export default {
  w: W, h: H, fps: 30, dur: 12, plates: [lane], marks: [0, .5, 1.2, 1.75, 1.95, 2.3, 2.9, 3.5, 3.8, 3.95, 4.15, 4.8, 5.6, 6.0, 6.15, 6.4, 6.9, 7.2, 7.6, 8.2, 8.7, 9.0, 9.7, 10.1, 10.4, 10.7, 11.2, 11.9],
  async load() { await fonts({ [F]: '/fonts/Geist-VF.ttf' }); await lane.load(); { const r = await fetch('/plates/mother/person.json'); if (r.ok) who = await r.json(); else { console.warn('plates/mother is not rendered yet: run people.py'); who = { n: 71, fps: 30, hips: Array(72).fill([0, 0, .84]) }; } } const g = new OffscreenCanvas(8, 8).getContext('2d'); sky = g.createLinearGradient(0, 0, 0, H); sky.addColorStop(0, '#DDE4EA'); sky.addColorStop(.55, '#EFF1F2'); sky.addColorStop(1, '#E3E4E3'); wb = width(g, 'Baarish', { size: 62, family: F, weight: 700, track: -.04 }); wn = width(g, 'Bar\u0131sh', N); wi = width(g, 'Bar', N) + width(g, '\u0131', N) / 2 - 8; },
  prepare: (t) => t > T0 - .5 && t < T1 + .5 ? lane.ready(t - T0, 1) : null,
  draw(g, t) { const L = t - T0;
    if (t < 4.35) { paper(g, t); if (t < 2.1) warn(g, t); need(g, t); spots(g, t, 2.45, 30); rain(g, t, clamp((t - 2.5) / .8)); }
    // the lane opens under the umbrella, closes under it again
    const m = go(t, 3.38, .40, 'move'), n = go(t, 6.08, .46, 'move');
    if (t >= 5.7 && t < 8.86) map(g, t);
    if (t > 3.62 && t < 6.5) { const [ax, ay] = t < 5 ? blendTo(flat(t), real(L), m)([0, 0, 21]) : real(L)([0, -10, 12]), r = t < 5 ? 2300 * go(t, 3.62, .62, 'drop') : 1500 * (1 - go(t, 5.78, .40, 'move')); if (r > 1) { g.save(); disc(g, ax, ay, r); g.clip(); lane.draw(g, clamp(L, 0, 2.29), W, H); g.restore(); } }
    if (t > 6.2 && t < 8.7) rain(g, t, .55);
    if (t > 8.6) { const r = 2300 * go(t, 8.6, .46, 'drop'), [x, y] = t < 8.86 ? seen(t) : [CX, 900]; g.save(); disc(g, x, y, r); g.clip(); paper(g, t); g.restore(); const z = 1 + .06 * clamp((t - 9.9) / 2.1); at(g, CX, 960, z, 0, () => { g.translate(-CX, -960); ask(g, t); name(g, t); }); }
    // the umbrella itself, always on top, one path from the first frame to the last
    let to, o = {}; const z = 1 + .06 * clamp((t - 9.9) / 2.1), push = (f) => (p) => { const [x, y] = f(p); return [CX + (x - CX) * z, 960 + (y - 960) * z]; };
    if (t < 3.38) { to = flat(t); o = { shadow: clamp((t - 1.8) / .3), open: mix(.92, 1, spring(t - 1.9, 3, .5)) }; if (t < 1.8 && curve.leave((t - 1.8) / .26) > 0) return; }
    else if (t < 4.5) to = blendTo(flat(t), real(L), m); else if (t < 5.72) return; else if (t < 6.56) to = blendTo(real(Math.min(L, 2.29)), walk(t), n);
    else if (t < 8.6) { to = walk(t); o = { shadow: .7 }; } else if (t < 9.94) { const u = go(t, 8.6, .5, 'move'); to = blendTo(walk(t), above(CX, 560, 150 * (1 + .05 * Math.sin(t * 5)), 4.2 + .25 * (t - 9.94)), u); o = { shadow: .7 }; } else { to = push(last(t)); o = { shadow: .4 }; }
    // over the lane the flat one opens from its tip and the real one is there
    const hole = t > 3.96 && t < 4.5 ? go(t, 3.98, .42, 'move') : t >= 5.72 && t < 6.2 ? 1 - go(t, 5.72, .24, 'move') : 0;
    if (hole > 0) { const [ax, ay] = to([0, 0, 21]); g.save(); g.beginPath(); g.rect(-200, -200, W + 400, H + 400); g.arc(ax, ay, 520 * hole, 0, TAU, true); g.clip('evenodd'); umbrella(g, to, o); g.restore(); } else umbrella(g, to, o);
  } };
