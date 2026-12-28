// The catalogue of whole shots: node render.mjs shots --sheet. Four worlds on purpose, so nothing here reads as "the look".
import { TAU, at, box, disc, fonts } from '/lib/film.js';
import { blend } from '/lib/parts.js';
import { play } from '/lib/shots.js';
const W = 1080, H = 1920, TALL = { W, H };
const shine = (g, x0, y0, x1, y1, a = .4, b = .18) => { const f = g.createLinearGradient(x0, y0, x1, y1); f.addColorStop(0, `rgba(255,255,255,${a})`); f.addColorStop(.45, 'rgba(255,255,255,0)'); f.addColorStop(1, `rgba(40,20,10,${b})`); return f; };

/* a shirt button: rim, dish, two or four holes, thread in some */
const button = (g, s, { i, color }) => { const R = s * .5; disc(g, 0, 0, R); g.fillStyle = color; g.fill(); g.fillStyle = shine(g, -R, -R, R, R, .5, .3); g.fill();
  disc(g, 0, 0, R * .74); g.fillStyle = blend(color, '#2A1B12', .1); g.fill(); g.fillStyle = shine(g, R * .7, R * .7, -R * .7, -R * .7, .38, .2); g.fill();
  const four = i % 3, q = four ? [[-1, -1], [1, -1], [1, 1], [-1, 1]] : [[-1.2, 0], [1.2, 0]]; for (const [x, y] of q) { disc(g, x * R * .2, y * R * .2, R * .105); g.fillStyle = 'rgba(38,24,16,.78)'; g.fill(); g.beginPath(); g.arc(x * R * .2, y * R * .2, R * .105, .2, Math.PI * .75); g.lineWidth = R * .03; g.strokeStyle = 'rgba(255,255,255,.55)'; g.stroke(); }
  g.beginPath(); g.arc(0, 0, R * .87, Math.PI * 1.02, Math.PI * 1.5); g.lineWidth = R * .07; g.lineCap = 'round'; g.strokeStyle = 'rgba(255,255,255,.6)'; g.stroke(); };

/* a school bag from the front, soft enough to be squashed */
const bag = (g, s, { color }) => { const w = s * .94, h = s * .82, y = s * .09, d = blend(color, '#1A1020', .34);
  g.lineWidth = s * .05; g.strokeStyle = d; g.beginPath(); g.moveTo(-s * .13, -s * .3); g.bezierCurveTo(-s * .13, -s * .52, s * .13, -s * .52, s * .13, -s * .3); g.stroke();
  for (const k of [-1, 1]) { box(g, k * w * .47, y + h * .2, w * .16, h * .46, s * .06); g.fillStyle = d; g.fill(); }
  box(g, 0, y, w * .9, h, s * .2); g.fillStyle = color; g.fill(); g.fillStyle = shine(g, -w / 2, -h / 2, w / 2, h / 2, .34, .26); g.fill();
  g.setLineDash([s * .022, s * .016]); g.lineWidth = s * .007; g.strokeStyle = 'rgba(255,255,255,.6)'; box(g, 0, y - h * .02, w * .8, h * .88, s * .17); g.stroke(); g.setLineDash([]);
  box(g, 0, y + h * .2, w * .66, h * .44, s * .08); g.save(); g.shadowColor = 'rgba(30,16,30,.4)'; g.shadowBlur = s * .05; g.shadowOffsetY = s * .014; g.fillStyle = blend(color, '#FFFFFF', .1); g.fill(); g.restore(); g.fillStyle = shine(g, -w * .3, 0, w * .3, h * .44, .22, .18); g.fill();
  g.lineWidth = s * .014; g.strokeStyle = d; g.beginPath(); g.moveTo(-w * .27, y + h * .08); g.lineTo(w * .27, y + h * .08); g.stroke(); at(g, w * .2, y + h * .08, 1, 0, () => { box(g, 0, s * .03, s * .026, s * .07, s * .012); g.fillStyle = '#F4E7C8'; g.fill(); });
  for (const k of [-1, 1]) { box(g, k * w * .2, y - h * .33, w * .06, h * .36, s * .012); g.fillStyle = d; g.fill(); box(g, k * w * .2, y - h * .19, w * .1, h * .07, s * .01); g.lineWidth = s * .012; g.strokeStyle = '#F4E7C8'; g.stroke(); } };

/* parcels seen from above */
const parcel = (tape, stamp, own) => (g, s, { color }) => { color = own ?? color; const w = s * .94, h = s * .8; box(g, 0, 0, w, h, s * .03); g.fillStyle = color; g.fill(); g.fillStyle = shine(g, -w / 2, -h / 2, w / 2, h / 2, .3, .16); g.fill();
  g.fillStyle = tape; g.fillRect(-w / 2, -h * .09, w, h * .18); g.fillStyle = 'rgba(255,255,255,.22)'; g.fillRect(-w / 2, -h * .09, w, h * .03); g.fillStyle = 'rgba(40,20,10,.22)'; g.fillRect(-w / 2, -s * .004, w, s * .008);
  if (!stamp) return; at(g, w * .2, h * .2, 1, -.05, () => { g.save(); g.shadowColor = 'rgba(40,20,10,.3)'; g.shadowBlur = s * .02; g.shadowOffsetY = s * .006; g.fillStyle = '#FFFDF6'; g.fillRect(-w * .24, -h * .23, w * .48, h * .42); g.restore(); g.fillStyle = '#26211C'; for (let k = 0, x = -w * .2; x < w * .02; k++) { const q = s * (.005 + .008 * ((k * 7) % 3)); g.fillRect(x, -h * .17, q, h * .16); x += q + s * .009; }
    g.fillRect(-w * .2, h * .04, w * .36, h * .025); g.fillRect(-w * .2, h * .095, w * .25, h * .025); disc(g, w * .15, -h * .09, s * .052); g.fillStyle = '#E4572E'; g.fill(); }); };
const roll = (g, s, { color }) => { box(g, 0, 0, s * .98, s * .36, s * .05); g.fillStyle = color; g.fill(); g.fillStyle = 'rgba(255,255,255,.5)'; g.fillRect(-s * .49, -s * .12, s * .98, s * .04); g.fillStyle = 'rgba(40,20,10,.18)'; g.fillRect(-s * .47, s * .08, s * .94, s * .08); for (const k of [-1, 1]) { g.fillStyle = 'rgba(40,20,10,.35)'; box(g, k * s * .46, 0, s * .06, s * .36, s * .02); g.fill(); } };

export const LIST = [
  { shot: 'one-of-many', dur: 2.7, text: 'This one is yours', item: button, world: { ground: 'cloth', ink: '#1F2D27', accent: '#D8432B', paper: '#FBF6EA', family: 'Fraunces', weight: 500 } },
  { shot: 'pile', dur: 3, items: ['Maths', 'Urdu', 'Science', 'History', 'English', 'Drawing', 'Homework'], under: bag, seat: .19, world: { ground: 'daylight', ink: '#22283F', accent: '#3E6BD6', paper: '#FFF9EC', family: 'Unbounded', weight: 600, track: -.04 } },
  { shot: 'touch', dur: 2.3, text: 'Pay the bill', answer: 'Paid', world: { ground: 'paper', ink: '#1B2A22', accent: '#1F8A5B', paper: '#FFFFFF', family: 'Instrument Sans', weight: 600 } },
  { shot: 'pullback', dur: 3.2, thing: parcel('#F3D9A4', true), others: [parcel('#B98847', false, '#D9AE73'), parcel('#8E6231', true, '#CF9E60'), roll, parcel('#F1E2C4', false, '#C08F52')], text: 'Every box is going home', world: { ground: 'board', ink: '#33231A', accent: '#1E8A94', paper: '#F3E3C6', family: 'Bebas', weight: 400, track: 0 } },
];
let F; const film = { w: W, h: H, fps: 30, dur: LIST.reduce((a, q) => a + q.dur, 0), marks: [], async load() { await fonts({ Fraunces: '/fonts/Fraunces-VF.ttf', Unbounded: '/fonts/Unbounded-VF.ttf', 'Instrument Sans': '/fonts/InstrumentSans-VF.ttf', Bebas: '/fonts/BebasNeue-Regular.ttf' }); F = play(LIST, TALL); }, draw(g, t) { F.draw(g, t); } };
let e = 0; for (const q of LIST) { for (const k of [.12, .34, .56, .78, .97]) film.marks.push(+(e + q.dur * k).toFixed(2)); e += q.dur; }
export default film;
