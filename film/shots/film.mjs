// The catalogue of whole shots: node render.mjs shots --sheet. One look, twelve frames, a new hue and light for each.
import { at, box, disc, fonts } from '/lib/film.js';
import { ICONS, blend, icon } from '/lib/parts.js';
import { play } from '/lib/shots.js';
const W = 1080, H = 1920, ALL = Object.keys(ICONS);
const down = (g, s, color) => { const f = g.createLinearGradient(0, -s / 2, 0, s / 2); f.addColorStop(0, blend(color, '#FFFFFF', .28)); f.addColorStop(1, color); return f; };
const glyph = (name) => (g, s, { i, color }) => icon(g, name ?? ALL[(i * 7) % ALL.length], 0, 0, s, color, { w: 1.9 });
/* small pieces of interface */
const chart = (g, s, { color }) => [.42, .6, .5, .82, 1].forEach((h, i) => { box(g, (i - 2) * s * .2, s * .46 - h * s * .46, s * .13, h * s * .92, s * .04); g.fillStyle = i === 4 ? down(g, s, color) : blend(color, '#FFFFFF', .62); g.fill(); });
const page = (g, s, { color }) => { for (const [k, w] of [.55, .95, .95, .8, .95, .4].entries()) { box(g, -s * .48 + w * s * .48, s * (-.4 + k * .16), w * s * .96, s * .065, s * .03); g.fillStyle = k ? blend(color, '#FFFFFF', .6) : color; g.fill(); } };
const face = (g, s, { color }) => { g.save(); disc(g, 0, 0, s * .48); g.fillStyle = blend(color, '#FFFFFF', .72); g.fill(); g.clip(); disc(g, 0, -s * .1, s * .18); g.fillStyle = down(g, s, color); g.fill(); disc(g, 0, s * .5, s * .36); g.fill(); g.restore(); };
const song = (g, s, { color }) => { box(g, 0, 0, s, s, s * .16); const f = g.createLinearGradient(-s / 2, -s / 2, s / 2, s / 2); f.addColorStop(0, blend(color, '#FFFFFF', .5)); f.addColorStop(1, color); g.fillStyle = f; g.fill(); disc(g, 0, 0, s * .27); g.fillStyle = '#FFFFFF'; g.fill(); g.beginPath(); g.moveTo(-s * .07, -s * .12); g.lineTo(s * .13, 0); g.lineTo(-s * .07, s * .12); g.closePath(); g.fillStyle = color; g.fill(); };
const parcel = (g, s, { color }) => { box(g, 0, 0, s * .92, s * .8, s * .09); g.fillStyle = down(g, s, color); g.fill(); g.fillStyle = 'rgba(255,255,255,.5)'; g.fillRect(-s * .46, -s * .15, s * .92, s * .1); box(g, s * .2, s * .2, s * .32, s * .16, s * .03); g.fillStyle = '#FFFFFF'; g.fill(); };
const van = (g, s, { color }) => { box(g, -s * .12, -s * .06, s * .66, s * .48, s * .07); g.fillStyle = down(g, s, color); g.fill(); g.beginPath(); g.moveTo(s * .23, -s * .18); g.lineTo(s * .36, -s * .18); g.quadraticCurveTo(s * .42, -s * .18, s * .48, 0); g.lineTo(s * .48, s * .18); g.lineTo(s * .23, s * .18); g.closePath(); g.fillStyle = blend(color, '#FFFFFF', .45); g.fill(); for (const x of [-.24, .28]) { disc(g, x * s, s * .2, s * .11); g.fillStyle = '#1B2230'; g.fill(); disc(g, x * s, s * .2, s * .045); g.fillStyle = '#FFFFFF'; g.fill(); } };
const laptop = (g, s, { color }) => { box(g, 0, s * .03, s * .92, s * .62, s * .05); g.fillStyle = '#1B2230'; g.fill(); box(g, 0, s * .03, s * .86, s * .56, s * .03); g.fillStyle = blend(color, '#FFFFFF', .8); g.fill(); at(g, 0, s * .03, 1, 0, () => chart(g, s * .34, { color })); box(g, 0, s * .42, s * 1.0, s * .16, s * .04); g.fillStyle = '#D9DDE4'; g.fill(); box(g, 0, s * .37, s * .2, s * .035, s * .015); g.fillStyle = '#B9BEC8'; g.fill(); };
const plant = (g, s, { t, color }) => { for (const [a, h] of [[-.62, .56], [-.24, .8], [.18, .74], [.6, .52]]) { const k = a + .03 * Math.sin(t * 1.7 + a * 5), x = k * s * .62, y = s * .16 - h * s * .74; g.lineWidth = s * .018; g.lineCap = 'round'; g.strokeStyle = blend(color, '#0E2A1C', .3); g.beginPath(); g.moveTo(0, s * .18); g.quadraticCurveTo(k * s * .16, -s * .16, x, y); g.stroke(); at(g, x, y, 1, k * 1.1, () => { g.beginPath(); g.moveTo(0, s * .17); g.bezierCurveTo(-s * .17, s * .02, -s * .12, -s * .15, 0, -s * .19); g.bezierCurveTo(s * .12, -s * .15, s * .17, s * .02, 0, s * .17); const f = g.createLinearGradient(-s * .1, -s * .1, s * .1, s * .1); f.addColorStop(0, blend(color, '#FFFFFF', .45)); f.addColorStop(1, color); g.fillStyle = f; g.fill(); }); }
  g.beginPath(); g.moveTo(-s * .21, s * .13); g.lineTo(s * .21, s * .13); g.lineTo(s * .15, s * .47); g.quadraticCurveTo(s * .145, s * .5, s * .11, s * .5); g.lineTo(-s * .11, s * .5); g.quadraticCurveTo(-s * .145, s * .5, -s * .15, s * .47); g.closePath(); const f = g.createLinearGradient(-s * .2, 0, s * .2, 0); f.addColorStop(0, '#FFFFFF'); f.addColorStop(1, '#DCE3E0'); g.fillStyle = f; g.fill(); };
const world = (ground, accent, ink, family = 'Geist', more) => ({ ground, accent, ink, family, paper: '#FCFCFD', weight: 500, ...more });

export const LIST = [
  { shot: 'one-of-many', dur: 2.7, text: 'This one is yours', item: glyph(), world: world('dots', '#2F6BFF', '#0C1424') },
  { shot: 'pile', dur: 3, items: ['Rent is due', '42 unread emails', 'Call the bank', 'Fix the invoice', 'School fees', 'Two meetings moved', 'Reply to Sana'], under: laptop, seat: .22, world: world('corners', '#F0533A', '#24110D', 'Instrument Sans', { second: '#FFC98A' }) },
  { shot: 'clear', cut: 'hard', dur: 2.9, thing: glyph('check'), clutter: [page, chart, face, glyph('mail'), glyph('bell'), glyph('calendar')], text: 'Only this is left', world: world('beam', '#0E9C8E', '#08201F', 'Manrope') },
  { shot: 'touch', dur: 2.3, text: 'Pay the bill', answer: 'Paid', world: world('halo', '#00A05A', '#0B1613', 'Geist', { second: '#D9F56B' }) },
  { shot: 'two-truths', cut: 'hard', dur: 2.9, thing: song, text: 'One skip and it stops', answer: 'This one plays on', world: world('corners', '#E0368C', '#260A1A', 'Manrope', { second: '#FFB3A0' }) },
  { shot: 'word-acts', cut: 'hard', dur: 2.4, text: 'Then the price', word: 'dropped', world: world('horizon', '#FF5A1F', '#24110A') },
  { shot: 'route', cut: 'hard', dur: 3.6, thing: van, items: ['Packed', 'On the road', 'Your street', 'Your door'], world: world('dots', '#1D7FE0', '#0A1828', 'Instrument Sans') },
  { shot: 'hand-over', dur: 2.6, thing: parcel, text: 'From her shop to your hand', world: world('beam', '#EE8A00', '#241703', 'Geist', { second: '#FFE08A' }) },
  { shot: 'through', cut: 'hard', dur: 2.7, near: page, thing: song, text: 'It was here all along', world: world('halo', '#5B5BF0', '#10102C', 'Manrope', { second: '#FFC2E0' }) },
  { shot: 'weigh', cut: 'hard', dur: 2.8, number: 44, unit: 'hours', max: 60, text: 'Lost to paperwork every month', world: world('grid', '#E5432F', '#240F0C') },
  { shot: 'pullback', cut: 'hard', dur: 3, thing: face, others: [face, chart, page, glyph('chat'), glyph('heart')], text: 'You are never the only one', world: world('corners', '#0A9BD8', '#071D2A', 'Instrument Sans') },
  { shot: 'still', cut: 'hard', dur: 2.6, thing: plant, text: 'Tomorrow it grows again', world: world('horizon', '#1FA35B', '#0B1F14') },
];
let F; const film = { w: W, h: H, fps: 30, dur: +LIST.reduce((a, q) => a + q.dur, 0).toFixed(2), marks: [], async load() { await fonts({ Geist: '/fonts/Geist-VF.ttf', 'Instrument Sans': '/fonts/InstrumentSans-VF.ttf', Manrope: '/fonts/Manrope-VF.ttf' }); F = play(LIST, { W, H }); }, draw(g, t) { F.draw(g, t); } };
let e = 0; for (const q of LIST) { for (const k of [.1, .3, .46, .64, .95]) film.marks.push(+(e + q.dur * k).toFixed(2)); e += q.dur; }
export default film;
