// Stage demo: "Nothing moves without your yes." 2.8 s, 1080x1920. Shot S4 of docs/V16_PLAN.md. Look: node film/render.mjs film/stage-demo --sheet
import { clamp, mix, curve, go, hash, TAU, fonts, roll, width } from '/lib/film.js';
import { ui } from '/lib/ui.js';
import { stage } from '/lib/stage.js';
const W = 1080, H = 1920, INK = '#17171B', RED = '#D8141C', PRESS = 1.3;
/* the reel: 31 s of picture in five clips, 11 s of silence between them. Everything on screen comes from these two rows */
const CLIPS = [7, 5.5, 6, 6.5, 6], PAUSES = [2.4, 3.1, 1.9, 3.6], TOUCH = [1.6, 1.74, 1.87, 1.99, 2.1];   // the moment each clip meets the track
const U = .15, TALL = 1.15, HOVER = .42, TOP = .3, SEAM = .018;                                            // world units per second of reel; sizes
const at0 = CLIPS.map((_, i) => U * (CLIPS.slice(0, i).reduce((a, b) => a + b, 0) + PAUSES.slice(0, i).reduce((a, b) => a + b, 0)));
const shut = (j, t) => go(t, TOUCH[j + 1] + .02, .27, 'drop');                                               // pause j closes when the clip behind it has landed
const length = (t) => 42 - PAUSES.reduce((a, p, j) => a + p * shut(j, t), 0);
const left = (i, t) => at0[i] - PAUSES.slice(0, i).reduce((a, p, j) => a + (p * U - SEAM) * shut(j, t), 0);
const height = (i, t) => HOVER * (1 - clamp((t - TOUCH[i] + .27) / .27) ** 2.3) + .016 * Math.sin(TAU * (t * .55 + i * .19)) * (1 - go(t, PRESS - .25, .25, 'sine'));   // it falls and stops dead: weight, no bounce
const down = (t) => .75 * go(t, PRESS - .07, .07, 'leave') + .25 * go(t, PRESS, .1, 'start') - .55 * go(t, PRESS + .16, .3, 'move');
let S, size;

export default {
  w: W, h: H, fps: 30, dur: 2.8, live: true, marks: [0, .4, 1.2, 1.33, 1.6, 1.8, 2.0, 2.2, 2.75],
  async load() {
    await fonts({ Geist: '/fonts/Geist-VF.ttf' });
    const digits = (n) => Array.from({ length: n + 2 }, (_, i) => i % n).join('\n');
    const clips = await Promise.all(CLIPS.map((s, i) => ui('/ui/clip.html', { w: Math.round(s * U * 260), h: Math.round(TALL * 260), k: 2.4, state: (t, $) => { $('main').dataset.n = i; $('.s').textContent = s.toFixed(1) + ' s';
      if (!$('.wave').children.length) $('.wave').innerHTML = Array.from({ length: 60 }, (_, n) => `<i style="height:${Math.round(5 + 24 * hash(i * 71 + n) * (.35 + .65 * Math.abs(Math.sin(n * .43 + i))))}px"></i>`).join(''); } })));
    const rule = await ui('/ui/track.html', { w: 3000, h: 150, k: 1.6, state: (t, $) => { if (!$('.rule').children.length) $('.rule').innerHTML = Array.from({ length: 75 }, (_, s) => { const x = (2 + s * U) * 214.28; return `<i class="${s % 5 ? '' : 'five'}" style="left:${x.toFixed(1)}px"></i>` + (s % 5 ? '' : `<span style="left:${x.toFixed(1)}px">${Math.floor(s / 60)}:${String(s % 60).padStart(2, '0')}</span>`); }).join(''); } });
    const clock = await ui('/ui/console.html', { w: 400, h: 400, k: 2.4, state: (t, $) => { if (!$('.ones').textContent) { $('.ones').textContent = digits(10); $('.tens').textContent = digits(6); }
      const v = length(t), one = v % 10, ten = Math.floor(v / 10) + clamp(one - 9); $('.ones').style.transform = `translateY(${(-one).toFixed(3)}em)`; $('.tens').style.transform = `translateY(${(-ten).toFixed(3)}em)`;
      const n = PAUSES.filter((_, j) => shut(j, t) >= .5).length; $('.cut').textContent = n ? `${n} of 4 cut` : '4 pauses'; } });
    const label = await ui('/ui/button.html', { w: 330, h: 116, k: 2.4, state: (t, $) => { $('main').className = t >= PRESS + .1 ? 'done' : ''; $('span').textContent = t >= PRESS + .1 ? 'Accepted' : 'Accept'; } });
    const marks = await Promise.all(PAUSES.map((p) => ui('/ui/pause.html', { w: Math.round(p * U * 260), h: 88, k: 2.4, state: (t, $) => { $('b').textContent = p.toFixed(1) + ' s'; } })));

    S = await stage({ w: W, h: H, ground: '#DCE4EE', sun: [-.42, .86, .24], soft: .13, centre: [2.2, .5, .2], reach: 4.6 }); const T = S.THREE, add = (m, x = 0, y = 0, z = 0) => { m.position.set(x, y, z); S.scene.add(m); return m; };
    const track = add(S.slab({ w: 14, h: .7, d: TOP, r: .12, edge: .035, ui: rule, lit: .12 }), 5, TOP / 2, 0); track.rotation.x = -Math.PI / 2;
    const tile = CLIPS.map((s, i) => add(S.slab({ w: s * U, h: TALL, d: .2, r: .075, edge: .03, ui: clips[i], lit: .44 })));
    const red = PAUSES.map((p, j) => add(S.slab({ w: p * U - .07, h: .3, d: .2, r: .05, edge: .02, color: RED, ui: marks[j], lit: .22 })));
    /* the control she has in front of her: it leans back and stands on the ground */
    const desk = new T.Group(), lean = new T.Group(), a = -42 * Math.PI / 180, s = .88; desk.add(lean); desk.rotation.y = -50 * Math.PI / 180; lean.rotation.x = a; desk.position.set(-.62, s / 2 * Math.cos(a) + .08 * Math.sin(-a) - .06, 1.09); S.scene.add(desk);
    lean.add(S.slab({ w: s, h: s, d: .16, r: .12, edge: .045, ui: clock, lit: .2 })); const button = S.slab({ w: .67, h: .235, d: .13, r: .085, edge: .035, color: RED, ui: label, lit: .1 }); lean.add(button);

    S.pose = (t) => {
      tile.forEach((m, i) => m.position.set(left(i, t) + CLIPS[i] * U / 2, TOP + height(i, t) + TALL / 2, 0));
      red.forEach((m, j) => { const x0 = left(j, t) + CLIPS[j] * U, x1 = left(j + 1, t), k = (x1 - x0 - .07) / (PAUSES[j] * U - .07); m.visible = k > .01; m.scale.x = Math.max(k, .01); m.position.set((x0 + x1) / 2, TOP + .15, 0); });
      button.position.set(0, -.2, .135 - .06 * down(t));
      const push = 1 - 1 / mix(1, 1.06, go(t, PRESS, .95, 'move')), eye = [-3.6, 2.25, 3.14], look = [1.84, .66, 0];
      return { eye: eye.map((v, i) => mix(v, look[i], push)), look, fov: 44, focus: [-.4, .5, .9], lens: .015 };
    };
  },
  prepare: (t, q) => S.prepare(t, q),
  draw(g, t) {
    S.draw(g); const o = { family: 'Geist', weight: 600, track: -.045, color: INK }; size ??= Math.floor(100 * (W - 2 * 64) / width(g, 'without your yes.', { ...o, size: 100 }));
    ['Nothing moves', 'without your yes.'].forEach((s, i) => roll(g, s, 64, 214 + i * size * 1.02, { ...o, size }, t, -.12 + i * .16));
  },
};
