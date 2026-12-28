"""Whole shots (V16): every shot keeps its promises in both shapes, with long words, at any moment."""
import json
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
JS = """
import { fonts, disc } from '/lib/film.js'; import { SHOTS, FRAMES, play } from '/lib/shots.js';
const dot = (g, s, { color }) => { disc(g, 0, 0, s * .45); g.fillStyle = color; g.fill(); }, world = { ground: 'corners', ink: '#1B2A22', accent: '#1F8A5B', paper: '#FFFFFF', family: 'Geist' };
const LONG = 'Every single delivery finds its own door today', fill = { text: LONG, draw: dot, number: 44 }, bad = [];
const ok = (v, m) => { if (!v) bad.push(m); }, throws = (fn, re, m) => { try { fn(); bad.push(m + ': no error'); } catch (e) { ok(re.test(e.message), m + ': ' + e.message); } };
const slots = (d) => Object.fromEntries(Object.entries(d.slots).filter(([, k]) => !k.endsWith('?')).map(([n, k]) => [n, k === 'list' ? (n === 'items' ? [LONG, 'Two', { text: LONG, color: '#884422' }, 'Four'] : [dot, dot]) : fill[k]]));
async function run() {
  await fonts({ Geist: '/fonts/Geist-VF.ttf' });
  ok(Object.keys(SHOTS).length === 12 && new Set(Object.values(SHOTS).map((d) => d.frame)).size >= 10, 'twelve shots in ten kinds of picture');
  for (const [name, d] of Object.entries(SHOTS)) {
    for (const k of ['frame', 'means', 'slots', 'camera', 'min', 'max', 'make']) ok(d[k] !== undefined, `${name} has no ${k}`);
    ok(FRAMES.includes(d.frame) && Array.isArray(d.means) && d.means.length, `${name}: frame or means`);
    ok(Object.values(d.slots).every((k) => /^(text|draw|number|list)\\??$/.test(k)), `${name}: slot kinds`);
    const s = slots(d), base = { W: 1080, H: 1920, world, ...s };
    throws(() => d.make({ ...base, dur: d.min - .1 }), new RegExp(`"${name}".*between ${d.min}`), 'too short'); throws(() => d.make({ ...base, dur: d.max + .1 }), /between/, 'too long'); throws(() => d.make({ ...base, dur: d.min, world: { ...world, ink: undefined } }), /world.ink/, 'no ink');
    for (const k of Object.keys(s)) throws(() => d.make({ ...base, dur: d.min, [k]: undefined }), new RegExp(`needs ${k}`), 'missing slot');
    for (const [W, H] of [[1080, 1920], [1920, 1080], [1080, 1080]]) for (const dur of [d.min, d.max]) {
      const at = 1.3, o = { ...base, W, H, at, dur }, q = d.make(o), where = `${name} ${W}x${H} ${dur}s`;
      ok(q.hits.length && q.hits.every((h) => h.t >= at && h.t <= at + dur && h.sound), `${where}: hits ${q.hits.map((h) => (h.t - at).toFixed(2))}`);
      const K = .4, g = new OffscreenCanvas(W * K, H * K).getContext('2d', { willReadFrequently: true }), px = (t) => { g.reset(); g.scale(K, K); q.draw(g, t); return g.getImageData(0, 0, W * K, H * K).data; };
      if (dur === d.min) { const mid = at + dur * .47, a = px(mid); px(at + dur * .9); const b = px(mid); let same = true; for (let i = 0; i < a.length; i++) if (a[i] !== b[i]) { same = false; break; } ok(same, `${where}: the same moment drew two pictures`); }
      const rest = at + dur - .04, h = q.hero(rest), e = .5; ok(h.x - h.w / 2 >= -e && h.x + h.w / 2 <= W + e && h.y - h.h / 2 >= -e && h.y + h.h / 2 <= H + e && h.w > 0, `${where}: hero leaves the frame`);
      if (!['small-in-wide', 'grid-of-many', 'off-centre'].includes(d.frame)) ok(h.w / W >= .45 && h.w / W <= 1, `${where}: hero covers ${(h.w / W).toFixed(2)}`);
      const real = g.fillText; let words = 0; g.fillText = function (s, x, y) { const m = this.getTransform(), n = this.measureText(s), X = [[x - n.actualBoundingBoxLeft, y], [x + n.actualBoundingBoxRight, y]].map(([u, v]) => (m.a * u + m.c * v + m.e) / K); words++; const px = parseFloat(this.font.match(/([\\d.]+)px/)[1]) * Math.hypot(m.a, m.b) / K; if (px < 24) bad.push(`${where}: "${s}" is ${px.toFixed(0)} px small`); if (Math.min(...X) < 59 || Math.max(...X) > W - 59) bad.push(`${where}: "${s}" runs from ${X.map(Math.round)}`); return real.call(this, s, x, y); };
      px(rest); ok(words > 0, `${where}: no words`); if (name === 'one-of-many') ok(Math.abs(h.w / h.h - 1) < .05, `${where}: the chosen one is cut by the frame`); }
  }
  // what a hurried author really types
  const base = { W: 540, H: 960, dur: 3, world }, make = (shot, o) => SHOTS[shot].make({ ...base, ...slots(SHOTS[shot]), ...o }), shoot = (q, t, H = 960) => { const g = new OffscreenCanvas(540, H).getContext('2d', { willReadFrequently: true }), said = [], real = g.fillText; g.fillText = function (s, x, y) { const m = this.getTransform(); said.push({ s, dir: this.direction, y: m.b * x + m.d * y + m.f }); return real.call(this, s, x, y); }; q.draw(g, t); return { said, data: g.getImageData(0, 0, 540, H).data }; };
  for (const name of Object.keys(SHOTS)) { const a = shoot(make(name, { world: { ...world, paper: '#FFF' } }), 2).data, b = shoot(make(name, {}), 2).data; ok(a.every((v, i) => v === b[i]), `${name}: #FFF is not #FFFFFF`);
    throws(() => make(name, { world: { ...world, paper: 'white' } }), /world.paper.*white/, `${name}: a colour name`); throws(() => make(name, { world: { ...world, ground: 'wood' } }), /no ground "wood"/, `${name}: a wrong ground must stop in load()`); throws(() => make(name, { W: undefined }), /W and H/, `${name}: no size`);
    const u = shoot(make(name, SHOTS[name].slots.items ? { items: ['سکول کی فیس!', 'شکریہ!'] } : { text: 'یہ آپ کا ہے!', answer: 'شکریہ!', word: 'گرا!' }), 2.9).said; ok(u.length && u.every((q) => q.dir === 'rtl' || /^\\d+$/.test(q.s)), `${name}: Urdu is set left to right`); }
  throws(() => make('one-of-many', { pick: 500 }), /pick is 500.*0 to/, 'pick'); throws(() => make('one-of-many', { count: 12 }), /count is 12.*40/, 'count'); throws(() => make('pullback', { others: ['a'] }), /others/, 'others'); throws(() => make('pile', { items: ['A', null] }), /items/, 'null item'); throws(() => make('pile', { items: Array(10).fill('x') }), /items.*9/, 'ten items'); throws(() => make('pile', { items: [{ text: 'a', color: 'red' }] }), /items.*red/, 'item colour');
  throws(() => make('word-acts', { act: 'sings' }), /act is "sings".*falls/, 'act'); throws(() => make('clear', { clutter: ['a'] }), /clutter/, 'clutter'); throws(() => make('weigh', { number: -1 }), /number is -1/, 'number'); throws(() => make('weigh', { number: 50, max: 40 }), /max is 40/, 'max'); throws(() => make('route', { items: ['A'] }), /2 to 7/, 'one place'); throws(() => make('route', { items: ['A', 'B', 'C', 'D', 'E', 'F'] }), /6 places need 3.6/, 'too many places for the time');
  for (const act of ['falls', 'grows', 'splits']) ok(shoot(make('word-acts', { act }), 2.9).said.length > 1, `word-acts ${act}: words are gone`);
  ok(shoot(make('pile', { items: [120, 45] }), 2.9).said.some((q) => q.s === '120'), 'numbers are words too');
  const nine = Array.from({ length: 9 }, (_, i) => 'No ' + i), seenAll = shoot(make('pile', { items: nine }), 2.95).said.filter((q) => q.y > 0).map((q) => q.s); ok(nine.every((s) => seenAll.includes(s)), 'nine named things must all be in the picture: ' + seenAll);
  { const q = make('pullback', {}); ok(q.hero(2.9).x - q.hero(2.2).x > 10, 'the hero rides on its belt'); }
  // a voice says when: `cue` moves the turning point of a shot onto its word
  for (const [name, sound] of [['touch', 'click'], ['one-of-many', 'tick'], ['pullback', 'air'], ['clear', 'sweep'], ['two-truths', 'thud'], ['word-acts', 'crack'], ['through', 'air'], ['hand-over', 'swipe'], ['weigh', 'thud']]) { const on = (o) => make(name, { dur: 3.8, ...o }).hits.find((h) => h.sound === sound).t; ok(Math.abs(on({ cue: 1.5 }) - on({}) - (1.5 - SHOTS[name].cue)) < 1e-6, `${name}: cue does not move the turn`); throws(() => make(name, { cue: 3.6, dur: 3.8 }), /cue is 3.6/, `${name}: a cue with no time left`); throws(() => make(name, { cue: .1 }), /cue is 0.1/, `${name}: a cue too early`); }
  { const own = { make: (o) => ({ hits: [{ t: o.at + 1, sound: 'x' }], hero: () => ({ x: 270, y: 480, w: 200, h: 200 }), draw(g) { g.fillStyle = '#336699'; g.fillRect(0, 0, 540, 960); } }) }, q = play([{ shot: own, dur: 2 }, { shot: 'touch', dur: 2, text: 'A', answer: 'B' }], { W: 540, H: 960, world }); ok(q.hits[0].t === 1 && shoot(q, .5).data[2] === 153, 'a shot of your own in play()'); }
  const D = Object.keys(SHOTS).map((shot) => ({ shot, dur: SHOTS[shot].min, ...slots(SHOTS[shot]) })), F = play(D, { W: 1080, H: 1920, world }); ok(Math.abs(F.dur - D.reduce((a, q) => a + q.dur, 0)) < 1e-9 && F.hits.every((h, i) => !i || h.t >= F.hits[i - 1].t) && F.hits.at(-1).t <= F.dur, 'play adds up');
  ok(F.shots.every((s, i) => i < 2 || s.cut !== F.shots[i - 1].cut), 'the same handover twice running'); for (let i = 0; i < 60; i++) shoot({ draw: (g, t) => { g.scale(.5, .5); F.draw(g, t); } }, F.dur * i / 50 - .3);
  throws(() => play([{ shot: 'nope', dur: 2 }], { W: 9, H: 9, world }), /touch/, 'unknown shot');
  console.error('RESULT ' + JSON.stringify(bad));
}
export default { w: 90, h: 160, fps: 30, dur: 1, marks: [0], load: run, draw() {} };
"""


@unittest.skipUnless(shutil.which("ffmpeg") and (ROOT / "film/node_modules/playwright-core").exists(), "run film/start.py doctor --fix first")
class Shots(unittest.TestCase):
    def test_every_shot_keeps_its_promises(self):
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / "film.mjs").write_text(JS, encoding="utf-8")
            r = subprocess.run(["node", str(ROOT / "film/render.mjs"), d, "--still", "0", "--workers", "1"], capture_output=True, text=True, encoding="utf-8")
            found = [line.split("RESULT ", 1)[1] for line in r.stderr.splitlines() if "RESULT " in line]
            self.assertTrue(found, r.stderr[-1500:])
            bad = json.loads(found[0])
            self.assertFalse(bad, "\n" + "\n".join(bad))


if __name__ == "__main__":
    unittest.main()
