// shots.js: whole shots, ready to direct. A shot is an idea with its own frame, order of events and rest; you bring the words, the drawn things and the world.
//   const F = play([{ shot: 'touch', dur: 2.6, text: 'Pay the bill', answer: 'Paid' }, { shot: 'pile', dur: 3, items: […], under: bag }], { W, H, world });   // in load(), after the fonts
//   F.draw(g, t)   F.dur   F.hits → [{ t, sound }] for cues.json
// world = { ground: a name from grounds.js, tint?, ink, accent, paper, family, weight? }
// A 'draw' slot is (g, s, { t, i, color }) => …: draw the thing round 0,0 inside an s x s square, lit from the upper left, in `color` where that makes sense.
import { WEIGHT, TAU, anticipate, arc, at, box, camera, cascade, clamp, curve, disc, fillShadow, font, go, hash, layer, logmix, mix, spring, text } from './film.js';
import { blend, lines } from './parts.js';
import { ground, PAD } from './grounds.js';

export const FRAMES = ['macro', 'full-bleed', 'off-centre', 'top-down', 'split', 'grid-of-many', 'small-in-wide', 'through', 'path', 'in-hand', 'type-only', 'headline-over-object'];

/* ---------- what every shot shares ---------- */
let pen, made = new Map();
const ruler = () => pen ??= new OffscreenCanvas(8, 8).getContext('2d');
const floor = (o) => { const k = [o.world.ground, o.world.tint, o.W, o.H].join(); if (!made.has(k)) made.set(k, ground(o.world.ground, o.W, o.H, { tint: o.world.tint })); return made.get(k); };
/** the ground under a camera: it moves with it at its own depth and always covers the frame */
const stand = (g, o, { x, y, zoom, rot = 0 }, depth) => { const { W, H } = o, z = Math.max(1, zoom ** depth), tilt = Math.abs(rot), move = (c, m, other) => { const spare = Math.max(0, (m / 2 + PAD) * z - m / 2 - other / 2 * tilt); return m / 2 + clamp((m / 2 - c) * depth * z, -spare, spare); };
  at(g, move(x, W, H), move(y, H, W), z, rot, () => { g.imageSmoothingQuality = 'high'; g.drawImage(floor(o), -W / 2 - PAD, -H / 2 - PAD); }); };
/** the biggest type, up to `most`, that sits in `max` px on at most `n` rows */
const say = (o, s, max, most, n = 1) => { const rtl = /[\u0590-\u08ff]/.test(s), f = { family: o.world.family, weight: o.world.weight ?? 600, track: rtl ? 0 : o.world.track ?? -.03, rtl }, g = ruler(); let size = most, rows; for (; size > 8; size *= .96) { rows = lines(g, s, max, { ...f, size }); font(g, { ...f, size }); if (rows.length <= n && rows.every((r) => g.measureText(r).width <= max)) break; } return { ...f, size, rows }; };
const wide = (g, f) => { font(g, f); return Math.max(...f.rows.map((r) => g.measureText(r).width)); };
/** rows round y, from the left edge x; Urdu and Arabic run from the right edge of the `room` instead */
const write = (g, f, x, y, color, room) => { g.save(); if (f.rtl) { g.direction = 'rtl'; x += room ?? wide(g, f); } f.rows.forEach((r, i) => text(g, r, x, y + (i - (f.rows.length - 1) / 2) * f.size * (f.rtl ? 1.35 : 1.02) + f.size * .35, { ...f, color, align: f.rtl ? 'right' : 'left' })); g.restore(); };
const scaleOf = (g) => { const m = g.getTransform(); return Math.hypot(m.a, m.b); };
/** a still picture of a drawn thing, so forty of them cost nothing and each casts ONE shadow */
const sprite = (draw, px, info) => { const c = new OffscreenCanvas(px * 1.5, px * 1.5), g = c.getContext('2d'); g.translate(px * .75, px * .75); draw(g, px, { t: 0, i: 0, ...info }); return { c, px }; };
/** lay it down: lift 0 = touching, 1 = held up. The light is upper left, so the shadow runs down right and softens as it rises */
const lay = (g, sp, x, y, s, rot, lift = 0, a = .3) => { const k = s / sp.px, m = g.getTransform(), z = Math.hypot(m.a, m.b); at(g, x, y, k, rot, () => { g.shadowColor = `rgba(44,32,24,${a * (1 - .45 * clamp(lift))})`; g.shadowOffsetX = s * z * (.022 + .16 * lift); g.shadowOffsetY = s * z * (.04 + .24 * lift); g.shadowBlur = s * z * (.05 + .22 * lift); g.imageSmoothingQuality = 'high'; g.drawImage(sp.c, -sp.c.width / 2, -sp.c.height / 2); }); };
const light = (c) => { const [r, g, b] = blend(c, c, 0).match(/\d+/g); return .3 * r + .59 * g + .11 * b; };
const fade = (c, a) => blend(c, c, 0).replace('rgb(', 'rgba(').replace(')', `,${a})`);
const inkOn = (o, c) => light(c) > 150 ? o.world.ink : '#FFFFFF';
/** a box of the world as the camera sees it, kept inside the frame */
const seen = (o, cam, b) => { const x = o.W / 2 + (b.x - cam.x) * cam.zoom, y = o.H / 2 + (b.y - cam.y) * cam.zoom, L = clamp(x - b.w * cam.zoom / 2, 0, o.W), R = clamp(x + b.w * cam.zoom / 2, 0, o.W), T = clamp(y - b.h * cam.zoom / 2, 0, o.H), B = clamp(y + b.h * cam.zoom / 2, 0, o.H); return { x: (L + R) / 2, y: (T + B) / 2, w: R - L, h: B - T }; };
const thump = (q) => q <= 0 ? 0 : Math.exp(-10 * q) * Math.sin(24 * q);       // pushed down, comes back, done in a third of a second

/* ---------- the shots ---------- */
const KIND = { text: 'string', draw: 'function', number: 'number' };
const shot = (name, d) => ({ ...d, make(o) {
  const bad = (m) => { throw new Error(`shot "${name}": ${m}`); };
  if (!(o.dur >= d.min && o.dur <= d.max)) bad(`dur is ${o.dur} s; it works between ${d.min} and ${d.max} s`);
  if (!(o.W > 0 && o.H > 0)) bad('W and H, the size of the film, are missing');
  for (const k of ['ground', 'ink', 'accent', 'paper', 'family']) if (!o.world?.[k]) bad(`world.${k} is missing`);
  const colour = (c, k) => { try { blend(c, c, 0); } catch (e) { bad(`${k}: ${e.message}`); } }; for (const k of ['ink', 'accent', 'paper']) colour(o.world[k], `world.${k}`); if (o.skin) colour(o.skin, 'skin');
  for (const [k, kind] of Object.entries(d.slots)) { const may = kind.endsWith('?'), v = o[k], want = kind.replace('?', ''); if (v === undefined) { if (!may) bad(`needs ${k} (${want})`); } else if (want === 'list' ? !Array.isArray(v) || !v.length : typeof v !== KIND[want]) bad(`${k} must be a ${want}`); }
  if (o.cue !== undefined && !(o.cue >= d.cue && o.cue <= o.dur - (d.min - d.cue))) bad(`cue is ${o.cue}; here it can be ${d.cue} to ${+(o.dur - d.min + d.cue).toFixed(2)} s after the shot begins`);
  d.check?.(o, bad, colour); o = { at: 0, ...o }; floor(o); return d.make(o);            // the ground is drawn here, in load(), not at the first frame that needs it
} });

const many = (o) => { const n = o.count ?? 45, cols = Math.max(1, Math.round(Math.sqrt(n * o.W / o.H))), rows = Math.ceil(n / cols); return { cols, rows, n: cols * rows }; };
export const SHOTS = {
  /* a finger lands → the control sinks 2 frames later → it answers 4 frames later → light runs off it */
  touch: shot('touch', { frame: 'macro', means: ['someone acts', 'a decision', 'it starts', 'one tap', 'done'], slots: { text: 'text', answer: 'text', skin: 'text?', cue: 'number?' }, cue: .56, camera: 'leans in with the finger, gives way on contact, then still', min: 1.9, max: 4, make(o) {
    const { W, H, world: w } = o, tall = H > W, cw = tall ? W * .84 : W * .62, ch = tall ? cw * .74 : H * .5, r = ch * .27, deep = ch * .13, X = W / 2, Y = H * (tall ? .47 : .46);
    const land = o.at + (o.cue ?? .56), sink = land + 2 / 30, reply = land + 4 / 30, off = land + .3, px = X + cw * .3, py = Y + ch * .27, hover = [px + ch * .16, py + ch * .2];      // it lands beside the words, never on them
    const A = say(o, o.text, cw * .66, ch * .27, 2), B = say(o, o.answer, cw * .72, ch * .44, 2);
    const cam = camera([[o.at, { x: X, y: Y + H * .012, zoom: 1, rot: -.045 }], [land, { x: X + W * .012, zoom: 1.05, rot: -.03 }, 'glide', .5], [land + .5, { x: X, y: Y + H * .02, zoom: 1.02, rot: 0 }, 'punch', .42]]);
    const down = (t) => go(t, sink, .07, 'start') * (1 - .62 * spring(t - off, 3.2, .55)), flood = (t) => go(t, reply, .27, 'linear');
    const far = Math.hypot(cw, ch);
    const words = (g, f, col, y, a, k, home) => { if (a <= 0) return; const long = wide(g, f); g.save(); g.globalAlpha = a; at(g, mix(X - cw * .4, X - long / 2, home) + long / 2, mix(y - ch * .12, y, home), k, 0, () => write(g, f, -long / 2, 0, col)); g.restore(); };
    return { hits: [{ t: land, sound: 'tap' }, { t: sink + .03, sound: 'press' }, { t: reply + .14, sound: 'answer' }], hero: (t) => seen(o, cam(t), { x: X, y: Y, w: cw, h: ch }),
      draw(g, t) { const c = cam(t), d = deep * (1 - .72 * down(t)), y = Y + deep - d, f = flood(t), R = far * 1.2 * f; stand(g, o, c, .6);
        layer(g, W, H, c, 1, () => {
          for (const [lag, k] of [[0, .5], [.09, .3]]) { const q = go(t, reply + .1 + lag, .62, 'start'); if (q > 0 && q < 1) { g.save(); g.globalAlpha = k * (1 - q) ** 1.4; box(g, X, Y + deep * .6, cw + 2 * q * W * .34, ch + 2 * q * W * .34, r + q * W * .3); g.lineWidth = mix(60, 6, q) * W / 1080; g.strokeStyle = w.accent; g.stroke(); g.restore(); } }
          box(g, X, Y + deep * .72, cw + 34, ch + deep * .5 + 34, r + 17); g.fillStyle = 'rgba(44,32,24,.13)'; g.fill();                                             // the seat it sinks into
          box(g, X, Y + deep, cw, ch, r); fillShadow(g, blend(blend(w.paper, w.accent, f), '#2A1B12', .3), { y: 34 * d / deep + 6, blur: 70 * d / deep + 14, a: .3 });
          box(g, X, (y + Y + deep) / 2, cw, ch + Y + deep - y, r); g.fillStyle = blend(blend(w.paper, w.accent, f), '#2A1B12', .3); g.fill();
          box(g, X, y, cw, ch, r); g.save(); g.clip(); g.fillStyle = w.paper; g.fillRect(X - cw, y - ch, 2 * cw, 2 * ch); words(g, A, w.ink, y, 1 - go(t, sink, .07, 'linear'), 1, 0);       // the old words are gone before the colour comes
          if (f > 0) { const p = g.createRadialGradient(px, py + y - Y, 0, px, py + y - Y, R); p.addColorStop(0, w.accent); p.addColorStop(.72, w.accent); p.addColorStop(1, fade(w.accent, 0)); g.fillStyle = f < 1 ? p : w.accent; g.fillRect(X - cw, y - ch, 2 * cw, 2 * ch); const q = go(t, reply + .15, ...WEIGHT.light); words(g, B, inkOn(o, w.accent), y, clamp(q * 1.4), .9 + .1 * q, spring(t - off - .08, 2.4, .8)); }
          { const v = g.createLinearGradient(X - cw / 2, y - ch / 2, X + cw * .2, y + ch / 2); v.addColorStop(0, 'rgba(255,255,255,.3)'); v.addColorStop(.5, 'rgba(255,255,255,0)'); v.addColorStop(1, 'rgba(40,24,16,.09)'); g.fillStyle = v; g.fillRect(X - cw, y - ch, 2 * cw, 2 * ch); } g.restore();
          box(g, X, y, cw - 5, ch - 5, r - 2); g.lineWidth = 5; const e = g.createLinearGradient(0, y - ch / 2, 0, y + ch / 2); e.addColorStop(0, 'rgba(255,255,255,.85)'); e.addColorStop(.3, 'rgba(255,255,255,.1)'); e.addColorStop(1, 'rgba(255,255,255,0)'); g.strokeStyle = e; g.stroke();
          const gl = go(t, reply + .55, 1.1, 'move'); if (gl > 0 && gl < 1) { box(g, X, y, cw, ch, r); g.save(); g.clip(); g.transform(1, 0, -.4, 1, 0, 0); const q = X + ch * .2 + y * .4 + mix(-cw * .8, cw * .9, gl), n = g.createLinearGradient(q - ch * .4, 0, q + ch * .4, 0); n.addColorStop(0, 'rgba(255,255,255,0)'); n.addColorStop(.5, 'rgba(255,255,255,.26)'); n.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = n; g.fillRect(q - ch, y - ch, 2 * ch, 2 * ch); g.restore(); }
          const come = go(t, o.at - .1, land - o.at - .08, 'drop'), strike = go(t, land - .1, .1, 'leave'), away = curve.leave((t - off) / .42), high = away > 0 ? away : mix(mix(1, .45, come), 0, strike), from = [px + W * .5, py + H * .42];      // comes, hangs for a moment, strikes
          if (high < 1) { const [fx, fy] = away > 0 ? arc(t, off, .42, [px, py], from, { bend: -.08, ease: 'leave' }) : strike > 0 ? mix(hover, [px, py], strike) : arc(t, o.at - .1, land - o.at - .08, from, hover, { bend: .1, ease: 'drop' }); fingertip(g, fx, fy + (y - Y), ch * .42 * (1 + .14 * high), -.5 - .1 * high, high, down(t), o.skin); }
 }); } };
  } }),

  /* the camera leaves a detail → the rest of the world was already there, already moving */
  pullback: shot('pullback', { frame: 'small-in-wide', means: ['it is bigger than you thought', 'one part of a system', 'scale', 'distance', 'where it really is'], slots: { thing: 'draw', others: 'list', text: 'text', cue: 'number?' }, cue: .5, check(o, bad) { if (o.others.some((d) => typeof d !== 'function')) bad('others must be a list of drawings, (g, s, { color }) => …'); }, camera: 'leaves a close-up in one long pull, then still', min: 2.2, max: 5, make(o) {
    const { W, H, world: w } = o, tall = H > W, S = Math.min(W, H), hs = S * (tall ? .15 : .17), pitch = hs * 1.62, top = -pitch * .2, deck = H * (tall ? .70 : .72), rows = Math.round((deck - top) / pitch), row = Math.floor(rows * (tall ? .5 : .45));
    const ride = W * .3 / o.dur, hx = (t) => W * .36 + ride * (t - o.at), y = (r) => top + (r + .5) * (deck - top) / rows, hy = y(row), z0 = (tall ? W * .84 : H * .8) / hs, go0 = o.at + (o.cue ?? .5), len = 1.05;
    const side = Math.max(70, W * .07), pad = S * .055, F = say(o, o.text, W - 2 * side - 2 * pad, H * (tall ? .075 : .12), tall ? 2 : 1), cardH = F.rows.length * F.size * (F.rtl ? 1.35 : 1.02) + pad * 1.3, stick = go0 + len - .12, pic = o.others.map((d, i) => sprite(d, 220, { i, color: blend(w.paper, w.ink, .06 + .22 * hash(i + 3)) })), big = sprite(o.thing, 900, { color: w.accent });
    const cam = (t) => { const u = t < go0 ? 0 : go(t, go0, len, 'move'), z = logmix(z0, 1, u) * (1 + .03 * (1 - go(t, go0, o.dur - .5, 'sine'))), s = u; const X = hx(t); return { x: X - (X - W / 2) * s / z, y: hy - (hy - H / 2) * s / z, zoom: z, rot: .06 * (1 - u) }; };
    const lanes = Array.from({ length: rows }, (_, r) => ({ r, y: y(r), v: r === row ? ride : (r % 2 ? -1 : 1) * hs * (.55 + .7 * hash(r + 4)), gap: hs * (1.5 + .5 * hash(r + 9)), off: r === row ? hx(o.at) : W * hash(r + 2) }));
    return { hits: [{ t: go0 + .3, sound: 'air' }, { t: stick + .28, sound: 'paper' }], hero: (t) => seen(o, cam(t), { x: hx(t), y: hy, w: hs, h: hs }),
      draw(g, t) { const c = cam(t), q = t - o.at; stand(g, o, c, 1);
        layer(g, W, H, c, 1, () => { const h = (deck - top) / rows, z = scaleOf(g), at0 = hx(t);
          for (const L of lanes) { const dir = L.v < 0 ? -1 : 1; g.save(); g.fillStyle = blend(w.paper, w.ink, L.r % 2 ? .1 : .06); g.shadowColor = 'rgba(44,32,24,.28)'; g.shadowBlur = 16 * z; g.shadowOffsetY = 7 * z; g.fillRect(-W, L.y - h * .41, 3 * W, h * .82); g.restore();
            g.fillStyle = 'rgba(255,255,255,.6)'; g.fillRect(-W, L.y - h * .41, 3 * W, 2.5); g.fillStyle = `rgba(44,32,24,.16)`; g.fillRect(-W, L.y + h * .41 - 2.5, 3 * W, 2.5);
            const run = L.v * q, st = hs * .5; g.strokeStyle = 'rgba(44,32,24,.075)'; g.lineWidth = 3; g.beginPath(); for (let x = ((run % st) + st) % st - st * 2; x < W + st * 2; x += st) { g.moveTo(x - dir * h * .1, L.y - h * .37); g.lineTo(x + dir * h * .1, L.y); g.lineTo(x - dir * h * .1, L.y + h * .37); } g.stroke(); }
          for (const L of lanes) { const n = Math.ceil(W / L.gap) + 4, span = n * L.gap; for (let i = 0; i < n; i++) { if (L.r === row && i === 0) continue; const s = hs * (.74 + .2 * hash(L.r * 31 + i)); let x = L.r === row ? at0 + (i > n / 2 ? i - n : i) * L.gap * 1.12 : (((L.off + i * L.gap + L.v * q) % span) + span) % span - 2 * L.gap; if (x < -hs * 2 || x > W + hs * 2) continue; lay(g, pic[(L.r * 5 + i * 3) % pic.length], x, L.y + (hash(i + L.r * 7) - .5) * h * .1, s, (hash(L.r * 13 + i * 3) - .5) * .16, .02); } }
          lay(g, big, at0, hy, hs, 0, .05, .34); at(g, at0, hy, hs / 900, 0, () => o.thing(g, 900, { t, i: 0, color: w.accent }));
          const e = go(t, stick, ...WEIGHT.card); if (t > stick) at(g, W / 2, (deck + H) / 2 - (1 - e) * S * .05, 1 + .22 * (1 - e), -.012 - .05 * (1 - e), () => { g.globalAlpha = clamp((t - stick) / .06); box(g, 0, 0, W - 2 * side, cardH, S * .012); fillShadow(g, blend(w.paper, '#FFFFFF', .6), { y: 8 + 60 * (1 - e), blur: 22 + 90 * (1 - e), a: .26 }); write(g, F, side + pad - W / 2, 0, w.ink, W - 2 * side - 2 * pad); g.globalAlpha = 1; }); }); } };      // a label stuck on the boards once the camera has arrived
  } }),

  /* forty things settle → one takes the colour and the others make room → the camera crashes to it → its label comes out */
  'one-of-many': shot('one-of-many', { frame: 'grid-of-many', means: ['this one matters', 'the right one', 'chosen', 'lost in the crowd'], slots: { item: 'draw', text: 'text', count: 'number?', pick: 'number?', tilt: 'number?', cue: 'number?' }, cue: .92, camera: 'still over the many, crashes to the one, rests', min: 2.3, max: 5, check(o, bad) { if (o.count !== undefined && !(o.count >= 40 && o.count <= 200)) bad(`count is ${o.count}; many means 40 to 200`); const { n } = many(o); if (o.pick !== undefined && !(Number.isInteger(o.pick) && o.pick >= 0 && o.pick < n)) bad(`pick is ${o.pick}; use a whole number from 0 to ${n - 1}, counted row by row`); }, make(o) {
    const { W, H, world: w } = o, tall = H * 1.3 > W, { cols, rows, n } = many(o), cx = W * 1.08 / cols, cy = H * 1.06 / rows, s0 = Math.min(cx, cy) * .74;
    const pick = o.pick ?? Math.floor(rows * .42) * cols + Math.floor(cols * .62), T = Array.from({ length: n }, (_, i) => { const c = i % cols, r = Math.floor(i / cols); return { x: W / 2 + (c - (cols - 1) / 2) * cx + (hash(i + 3) - .5) * cx * .17, y: H / 2 + (r - (rows - 1) / 2) * cy + (hash(i + 71) - .5) * cy * .17, rot: (hash(i + 17) - .5) * 1.1 * (o.tilt ?? 1), s: s0 * (.88 + .22 * hash(i + 41)) }; }), P = T[pick]; P.s = s0;
    const order = T.map((p, i) => [p.x + p.y * .8 + hash(i + 5) * cx * 1.6, i]).sort((a, b) => a[0] - b[0]).map((q) => q[1]), when = cascade(n, o.at - .12, { gap: .72 / n, spread: .6 }), start = []; order.forEach((i, k) => { start[i] = when[k]; });
    const turn = o.at + (o.cue ?? .92), crash = turn + .34, zoom = (tall ? Math.min(W * .66, H * .5) : H * .62) / s0, tw = (tall ? W * .8 : W * .4) / zoom, th = (tall ? Math.min(W * .25, H * .2) : H * .3) / zoom, tx = tall ? P.x : P.x + (s0 / 2 + tw * .5) * 1.02, ty = tall ? P.y + s0 * .5 + th * .72 : P.y;
    const F = say(o, o.text, (tw - th * .95) * zoom, th * zoom * .35, 2), look = tall ? { x: P.x, y: P.y + th * .72 } : { x: (P.x - s0 / 2 + tx + tw / 2) / 2, y: P.y };
    const cam = camera([[o.at, { x: W / 2, y: H / 2, zoom: 1.0, rot: 0 }], [turn, { zoom: 1.03 }, 'push', 9], [crash + .3, { ...look, zoom, rot: -.02 }, 'crash', .32], [o.at + o.dur + .4, { zoom: zoom * 1.025 }, 'push', 9]]);
    const tone = (i) => blend(w.paper, w.ink, .04 + .2 * hash(i + 23)), pic = T.map((p, i) => sprite(o.item, 260, { i, color: tone(i) })), hot = [0, 1].map((k) => sprite(o.item, 900, { i: pick, color: k ? w.accent : tone(pick) }));
    const out = crash + .27, hide0 = (e) => tall ? [0, -(1 - e) * th * 1.3] : [-(1 - e) * tw * 1.05, 0];
    return { hits: [...when.filter((_, k) => k % 6 === 3).map((q) => ({ t: q + .1, sound: 'settle' })), { t: turn + .03, sound: 'tick' }, { t: crash + .14, sound: 'air' }, { t: out + .1, sound: 'paper' }], hero: (t) => seen(o, cam(t), { x: P.x, y: P.y, w: P.s, h: P.s }),
      draw(g, t) { const c = cam(t), room = spring(t - turn - .08, 2.6, .75); stand(g, o, c, 1);
        layer(g, W, H, c, 1, () => { const put = (i) => { const p = T[i], u = go(t, start[i], ...WEIGHT.light), v = clamp((t - start[i]) / .06); if (t < start[i]) return; const me = i === pick, dx = p.x - P.x, dy = p.y - P.y, d = Math.hypot(dx, dy) || 1, k = me ? 0 : room * cx * .2 * Math.exp(-((d / (cx * 1.6)) ** 2) / 1.2), wave = turn - o.at - .85, far = wave > .4 ? wave / Math.ceil(wave / .9) : 0, q = t - o.at - .85, up = (me ? .16 * spring(t - turn, 3, .7) : 0) + (far && q > 0 && q < wave ? .2 * Math.exp(-((((q % far) / far * 1.5 - .25 - (p.x / W + p.y / H) / 2) / .1) ** 2)) : 0);      // while it waits for its cue, a wave weighs every one
            g.globalAlpha = v; const x = p.x + dx / d * k + (1 - u) * -cx * .12, y = p.y + dy / d * k - (1 - u) * cy * .22, s = p.s * (1 + .3 * (1 - u) + up * .7), rot = p.rot * (me ? 1 - spring(t - turn, 2.4, .8) : 1) + (1 - u) * .3 + k * .002 * (hash(i) - .5);
            if (!me) lay(g, pic[i], x, y, s, rot, .05 + .8 * (1 - u) + up); else { const f = go(t, turn, .22, 'start'); lay(g, hot[0], x, y, s, rot, .05 + .8 * (1 - u) + up); if (f > 0) { g.save(); g.globalAlpha = f; at(g, x, y, s / 900, rot, () => o.item(g, 900, { t, i, color: w.accent })); g.restore(); } } g.globalAlpha = 1; };
          for (let i = 0; i < n; i++) if (i !== pick) put(i);
          const e = go(t, out, ...WEIGHT.card); if (e > 0) { const hide = hide0(e), x = tx + hide[0], y = ty + hide[1], nick = th * .3, L = x - tw / 2, Tt = y - th / 2; g.save(); g.beginPath(); tall ? g.rect(P.x - tw, P.y, 2 * tw, H) : g.rect(P.x, P.y - H, W, 2 * H); g.clip();
            g.beginPath(); g.moveTo(L + nick, Tt); g.lineTo(L + tw, Tt); g.lineTo(L + tw, Tt + th); g.lineTo(L + nick, Tt + th); g.lineTo(L, Tt + th - nick); g.lineTo(L, Tt + nick); g.closePath(); fillShadow(g, w.paper, { y: 5, blur: 12, a: .26 }); disc(g, L + nick * 1.05, y, th * .075); g.fillStyle = blend(w.paper, w.ink, .55); g.fill(); g.lineWidth = th * .03; g.strokeStyle = blend(w.paper, w.accent, .8); g.stroke();
            at(g, L + th * .68, y, 1 / zoom, 0, () => write(g, F, 0, 0, w.ink, (tw - th * .95) * zoom));          // at its true size: a font with an optical size gets wider when it is set small
             g.restore(); }
          if (e > 0) { const a = [P.x - s0 * .1, P.y + s0 * .1], b = [tx - tw / 2 + th * .315 + hide0(e)[0], ty + hide0(e)[1]]; g.save(); g.beginPath(); g.moveTo(...a); g.bezierCurveTo(a[0] - s0 * .16, a[1] + s0 * .3, b[0] - s0 * .05, b[1] - s0 * .16, ...b); const z = scaleOf(g); g.lineWidth = s0 * .016; g.lineCap = 'round'; g.shadowColor = 'rgba(44,32,24,.4)'; g.shadowBlur = s0 * .012 * z; g.shadowOffsetX = g.shadowOffsetY = s0 * .012 * z; g.strokeStyle = blend(w.paper, w.ink, .3); g.stroke(); g.restore(); }      // the string comes from under the thing
          put(pick); }); } };
  } }),

  /* things fall with weight, faster and faster, and stack past the top edge; every hit pushes the ones below */
  pile: shot('pile', { frame: 'off-centre', means: ['burden', 'too much', 'it keeps coming', 'costs add up', 'waiting work'], slots: { items: 'list', under: 'draw', seat: 'number?' }, check(o, bad, colour) { if (o.items.length > 9) bad(`items has ${o.items.length} names; 9 is the most that can be read`); o.items.forEach((q, i) => { if (q === null || !['string', 'number', 'object'].includes(typeof q)) bad(`items[${i}] must be words, or { text, color }`); if (q.color) colour(q.color, `items[${i}].color`); }); }, camera: 'starts low on what carries it, is pushed back by every hit', min: 2.2, max: 5, make(o) {
    const { W, H, world: w } = o, tall = H > W, X = W * (tall ? .61 : W > H * 1.2 ? .64 : .58), Yf = H * (tall ? .9 : .93), us = tall ? W * .5 : H * .4, seat = us * (1 - (o.seat ?? 0)), sw = tall ? W * .66 : H * .64, room = Yf - seat + us * .2, th = Math.min(H * (tall ? .088 : .1), room / (o.items.length + .6)), cols = [w.accent, w.paper, blend(w.accent, w.ink, .55), blend(w.accent, w.paper, .6), blend(w.ink, w.paper, .1), blend(w.paper, w.accent, .22)];
    const I = []; for (let i = 0, high = 0; i < o.items.length || high < room + th * .35; i++) { const q = o.items[i % o.items.length], it = typeof q === 'object' ? q : { text: String(q) }, h = th * (.88 + .24 * hash(i + 6)), wd = sw * (.84 + .16 * hash(i + 12)); let f = it.text ? say(o, String(it.text), wd * .76, h * .6) : null; if (f && f.size < h * .34) f = say(o, String(it.text), wd * .76, h * .4, 2);      // the names come round again until the stack leaves the frame
      I.push({ h, w: wd, c: it.color ?? cols[i % cols.length], f, dx: (hash(i + 31) - .5) * sw * .13, rot: (hash(i + 44) - .5) * .05, side: hash(i + 8) < .5 ? -1 : 1 }); high += h; } const n = I.length;
    const T0 = o.at + .46, T1 = o.at + o.dur - .55, raw = cascade(n, 0, { gap: 1, spread: .3 }), hit = raw.map((v) => T0 + (T1 - T0) * (v / raw[n - 1]) ** .78), FALL = .24;
    const soft = (t) => { let c = 0; hit.forEach((h, k) => { if (t > h) c += .2 / n * go(t, h, .12, 'start') + .13 * thump(t - h) * (1 - .4 * k / n); }); return c; }, press = (t, j) => { let c = 0; for (let k = j + 1; k < n && hit[k] < t; k++) c += .2 * .72 ** (k - j - 1) * thump(t - hit[k]); return c; };
    const lean = (t) => hit.reduce((a, h, k) => a + (t > h ? I[k].side * .0035 * spring(t - h, 2.2, .5) : 0), 0) + .004 * Math.sin((t - o.at) * 2.6) * clamp((t - T0) / 1);
    const back = (t) => hit.reduce((a, h) => a + go(t, h, .5, 'start'), 0) / n, zl = tall ? 1.5 : 1.55, cam = (t) => { const u = clamp(back(t)), z = logmix(zl, 1, u), k = hit.reduce((a, h) => a + thump(t - h), 0); return { x: mix(X, W / 2, u) , y: mix(Yf - us * .62, H / 2, u) - k * H * .008, zoom: z, rot: 0 }; };
    const slab = (g, s) => { box(g, 0, 0, s.w, s.h, Math.min(16, s.h * .12) * Math.min(W, H) / 1080); const m = g.getTransform(), z = Math.hypot(m.a, m.b); g.save(); g.shadowColor = 'rgba(44,32,24,.3)'; g.shadowOffsetX = 20 * z; g.shadowOffsetY = 22 * z; g.shadowBlur = 40 * z; g.fillStyle = s.c; g.fill(); g.restore(); g.save(); g.clip(); const v = g.createLinearGradient(0, -s.h / 2, 0, s.h / 2); for (const [p, a, b] of [[0, 255, .42], [.1, 255, .12], [.5, 255, 0], [.82, 30, .1], [1, 30, .3]]) v.addColorStop(p, `rgba(${b && a === 30 ? '30,18,12' : '255,255,255'},${b})`); g.fillStyle = v; g.fillRect(-s.w / 2, -s.h / 2, s.w, s.h);
      const ink = inkOn(o, s.c); g.globalAlpha = .28; g.fillStyle = ink; for (const x of [-.445, -.425, .425, .44]) g.fillRect(s.w * x, -s.h / 2, s.w * .006, s.h); g.globalAlpha = 1; if (s.f) write(g, s.f, -s.w * .38, 0, ink, s.w * .76); g.restore(); };
    return { hits: hit.map((t) => ({ t, sound: 'thud' })), hero: (t) => seen(o, cam(t), { x: X, y: Yf - us * .45, w: us, h: us * .9 }),
      draw(g, t) { const c = cam(t), sq = soft(t), ln = lean(t); stand(g, o, { ...c, y: H / 2 + (c.y - H / 2) * .5 }, .45);
        layer(g, W, H, c, 1, () => { const fl = g.createLinearGradient(0, Yf, 0, Yf + H * .3), a = blend(w.paper, w.ink, .16); g.fillStyle = a; g.fillRect(-W, Yf - us * .06, 3 * W, H); fl.addColorStop(0, 'rgba(44,32,24,.16)'); fl.addColorStop(.35, 'rgba(44,32,24,.03)'); fl.addColorStop(1, 'rgba(44,32,24,0)'); g.fillStyle = fl; g.fillRect(-W, Yf - us * .06, 3 * W, H); g.fillStyle = 'rgba(255,255,255,.55)'; g.fillRect(-W, Yf - us * .06, 3 * W, 3);
          g.save(); g.filter = `blur(${(us * .026 * scaleOf(g)).toFixed(2)}px)`; g.fillStyle = `rgba(44,32,24,${.3 + .2 * back(t)})`; g.beginPath(); g.ellipse(X + us * .12, Yf + us * .012, us * .56, us * .06, 0, 0, TAU); g.fill(); g.restore();
          at(g, X, Yf, [1 + sq * .45, 1 - sq], 0, () => { g.translate(0, -us / 2); o.under(g, us, { t, i: 0, color: w.accent }); });
          let y = Yf - seat * (1 - sq); if (t > hit[0]) { g.save(); g.filter = `blur(${(us * .014 * scaleOf(g)).toFixed(2)}px)`; g.fillStyle = `rgba(30,18,12,${.42 * go(t, hit[0], .1, 'start')})`; g.beginPath(); g.ellipse(X + us * .02, y + us * .012, us * .36, us * .022, 0, 0, TAU); g.fill(); g.restore(); }
          for (let i = 0; i < n; i++) { const s = I[i], h = s.h * (1 - press(t, i)); if (t < hit[i] - FALL) break; const up = Yf - seat - y, q = clamp((t - hit[i] + FALL) / FALL), drop = q < 1 ? H * 1.15 * (1 - q * q) : 0; at(g, X + s.dx + Math.sin(ln) * (up + us) * 1.6, y - h / 2 - drop, [1 + press(t, i) * .12, h / s.h], s.rot * (q < 1 ? 1 + 3 * (1 - q) : 1) + ln, () => slab(g, s)); if (q === 1) y -= h; } }); } };
  } }),
};

/** a fingertip close to the lens. (x, y) is where the pad touches; high 0..1 = how far above the surface, press flattens the pad */
function fingertip(g, x, y, s, rot, high, press, skin = '#C08A67') { const L = s * 6, dark = blend(skin, '#4A2413', .42), lit = blend(skin, '#FFE9D6', .5), m = g.getTransform(), z = Math.hypot(m.a, m.b);
  const shape = (k) => { g.beginPath(); g.moveTo(-s * .5 * k, L); g.lineTo(-s * .5 * k, s * .42); g.bezierCurveTo(-s * .53 * k, -s * .1, -s * .34 * k, -s * .47, 0, -s * .47); g.bezierCurveTo(s * .34 * k, -s * .47, s * .53 * k, -s * .1, s * .5 * k, s * .42); g.lineTo(s * .56 * k, L); g.closePath(); };
  g.save(); g.translate(x + s * (.1 + .8 * high), y + s * (.14 + 1.1 * high)); g.rotate(rot); g.filter = `blur(${(s * (.05 + .3 * high) * z).toFixed(1)}px)`; g.globalAlpha = .34 * (1 - .5 * high); g.fillStyle = '#2C2018'; shape(1); g.fill(); g.restore();
  at(g, x, y, [1 + .06 * press, 1 - .03 * press], rot, () => { g.translate(0, s * .1); shape(1); const f = g.createLinearGradient(-s * .5, 0, s * .54, 0); f.addColorStop(0, blend(skin, lit, .35)); f.addColorStop(.28, lit); f.addColorStop(.62, skin); f.addColorStop(1, dark); g.fillStyle = f; g.fill(); g.save(); g.clip();
    const tip = g.createRadialGradient(-s * .1, -s * .1, s * .1, 0, s * .05, s * .75); tip.addColorStop(0, 'rgba(255,190,165,.0)'); tip.addColorStop(1, 'rgba(120,52,30,.16)'); g.fillStyle = tip; g.fillRect(-s, -s, 2 * s, 1.6 * s);
    for (const [q, a] of [[1.28, .2], [1.36, .14], [1.45, .18]]) { g.beginPath(); g.moveTo(-s * .4, s * q); g.quadraticCurveTo(0, s * (q + .07), s * .42, s * (q - .01)); g.lineWidth = s * .022; g.strokeStyle = `rgba(90,42,24,${a})`; g.stroke(); }
    const nail = () => { g.beginPath(); g.moveTo(-s * .27, s * .36); g.bezierCurveTo(-s * .31, -s * .04, -s * .25, -s * .35, 0, -s * .36); g.bezierCurveTo(s * .25, -s * .35, s * .31, -s * .04, s * .27, s * .36); g.bezierCurveTo(s * .17, s * .5, -s * .17, s * .5, -s * .27, s * .36); g.closePath(); };
    nail(); g.strokeStyle = 'rgba(90,40,24,.4)'; g.lineWidth = s * .035; g.stroke(); const v = g.createLinearGradient(-s * .25, -s * .3, s * .25, s * .4); v.addColorStop(0, blend(skin, '#FFF2EA', .8)); v.addColorStop(1, blend(skin, '#F4B9A4', .55)); g.fillStyle = v; g.fill(); g.save(); g.clip(); g.fillStyle = 'rgba(255,250,244,.8)'; g.beginPath(); g.ellipse(0, -s * .47, s * .4, s * .2, 0, 0, TAU); g.fill(); g.fillStyle = 'rgba(255,255,255,.4)'; g.beginPath(); g.ellipse(-s * .12, s * .02, s * .05, s * .2, .1, 0, TAU); g.fill(); g.restore(); g.restore(); }); }

/** shots one after another. How a shot begins (`cut`): 'open' = its world opens as a round hole in the hero of the shot before; 'dive' = the camera goes into that hero until it fills the frame;
 *  'hard' = a plain cut. `shot` may also be your own { make(o) → { draw, hero, hits } }. Without `cut` the three take turns, so no handover comes twice running */
const CUTS = ['open', 'hard', 'dive'];
export const play = (list, base = {}) => { let end = 0; const IN = .2; const S = list.map((q, i) => { const o = { ...base, ...q, world: { ...base.world, ...q.world }, at: end }, d = typeof q.shot === 'object' ? q.shot : SHOTS[q.shot], cut = q.cut ?? CUTS[(i + 2) % 3]; if (!d) throw new Error(`no shot "${q.shot}": ${Object.keys(SHOTS).join(', ')}`); if (!CUTS.includes(cut)) throw new Error(`no cut "${cut}": ${CUTS.join(', ')}`); end += q.dur; return { ...o, end, cut, ...d.make(o) }; });
  const about = (g, s, t, x, y, k, tx = x, ty = y) => at(g, tx, ty, k, 0, () => { g.translate(-x, -y); s.draw(g, t); });
  return { dur: end, shots: S.map(({ shot, at, end, cut }) => ({ shot, at, end, cut })), hits: S.flatMap((s) => s.hits).sort((a, b) => a.t - b.t),
    draw(g, t) { const i = t >= end ? S.length - 1 : Math.max(0, S.findIndex((s) => t < s.end)), s = S[i], b4 = S[i - 1], nx = S[i + 1], { W, H } = s, q = t - s.at;
      if (nx?.cut === 'dive' && t > s.end - IN) { const b = s.hero(t), u = clamp((t - s.end + IN) / IN) ** 2.4; return about(g, s, t, b.x, b.y, logmix(1, clamp(Math.max(W / b.w, H / b.h) * 1.25, 1, 9), u), mix(b.x, W / 2, u), mix(b.y, H / 2, u)); }
      if (b4 && s.cut === 'dive' && q < .3) return about(g, s, t, W / 2, H / 2, 1 + .5 * (1 - q / .3) ** 3);
      const u = b4 && s.cut === 'open' ? go(t, s.at, .46, 'drop') : 1, v = Math.min(1, u * 1.15); if (v >= 1) return s.draw(g, t);
      const b = b4.hero(t), w = W * v + Math.min(b.w, b.h) * 1.6 * v * (1 - v), h = mix(w, H, v ** 2), x = mix(b.x, W / 2, v), y = mix(b.y, H / 2, v);
      about(g, b4, t, b.x, b.y, logmix(1, clamp(W * 1.2 / b.w, 1.2, 5), u), x, y); if (v < .002) return;
      g.save(); box(g, x, y, w, h, Math.min(w, h) / 2 * (1 - v ** 3)); fillShadow(g, s.world.paper, { y: 30, blur: 90, a: .3 * (1 - v) }); g.clip(); about(g, s, t, W / 2, H / 2, Math.max(w / W, h / H), x, y); g.restore(); } }; };
