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
const dot = (g, s, { color }) => { disc(g, 0, 0, s * .45); g.fillStyle = color; g.fill(); }, world = { ground: 'paper', ink: '#1B2A22', accent: '#1F8A5B', paper: '#FFFFFF', family: 'Geist' };
const LONG = 'Every single delivery finds its own door today', fill = { text: LONG, draw: dot, number: 44 }, bad = [];
const ok = (v, m) => { if (!v) bad.push(m); }, throws = (fn, re, m) => { try { fn(); bad.push(m + ': no error'); } catch (e) { ok(re.test(e.message), m + ': ' + e.message); } };
const slots = (d) => Object.fromEntries(Object.entries(d.slots).filter(([, k]) => !k.endsWith('?')).map(([n, k]) => [n, k === 'list' ? (n === 'items' ? [LONG, 'Two', { text: LONG, color: '#884422' }, 'Four'] : [dot, dot]) : fill[k]]));
async function run() {
  await fonts({ Geist: '/fonts/Geist-VF.ttf' });
  for (const [name, d] of Object.entries(SHOTS)) {
    for (const k of ['frame', 'means', 'slots', 'camera', 'min', 'max', 'make']) ok(d[k] !== undefined, `${name} has no ${k}`);
    ok(FRAMES.includes(d.frame) && Array.isArray(d.means) && d.means.length, `${name}: frame or means`);
    ok(Object.values(d.slots).every((k) => /^(text|draw|number|list)\\??$/.test(k)), `${name}: slot kinds`);
    const s = slots(d), base = { W: 1080, H: 1920, world, ...s };
    throws(() => d.make({ ...base, dur: d.min - .1 }), new RegExp(`"${name}".*between ${d.min}`), 'too short'); throws(() => d.make({ ...base, dur: d.max + .1 }), /between/, 'too long'); throws(() => d.make({ ...base, dur: d.min, world: { ...world, ink: undefined } }), /world.ink/, 'no ink');
    for (const k of Object.keys(s)) throws(() => d.make({ ...base, dur: d.min, [k]: undefined }), new RegExp(`needs ${k}`), 'missing slot');
    for (const [W, H] of [[1080, 1920], [1920, 1080]]) for (const dur of [d.min, d.max]) {
      const at = 1.3, o = { ...base, W, H, at, dur }, q = d.make(o), where = `${name} ${W}x${H} ${dur}s`;
      ok(q.hits.length && q.hits.every((h) => h.t >= at && h.t <= at + dur && h.sound), `${where}: hits ${q.hits.map((h) => (h.t - at).toFixed(2))}`);
      const c = new OffscreenCanvas(W, H), g = c.getContext('2d', { willReadFrequently: true }), px = (t) => { g.reset(); q.draw(g, t); return g.getImageData(0, 0, W, H).data; };
      if (dur === d.min) { const mid = at + dur * .47, a = px(mid); px(at + dur * .9); const b = px(mid); let same = true; for (let i = 0; i < a.length; i++) if (a[i] !== b[i]) { same = false; break; } ok(same, `${where}: the same moment drew two pictures`); }
      const rest = at + dur - .04, h = q.hero(rest), e = .5; ok(h.x - h.w / 2 >= -e && h.x + h.w / 2 <= W + e && h.y - h.h / 2 >= -e && h.y + h.h / 2 <= H + e && h.w > 0, `${where}: hero leaves the frame`);
      if (!['small-in-wide', 'grid-of-many', 'off-centre'].includes(d.frame)) ok(h.w / W >= .45 && h.w / W <= 1, `${where}: hero covers ${(h.w / W).toFixed(2)}`);
      const real = g.fillText; let words = 0; g.fillText = function (s, x, y) { const m = this.getTransform(), n = this.measureText(s), X = [[x - n.actualBoundingBoxLeft, y], [x + n.actualBoundingBoxRight, y]].map(([u, v]) => m.a * u + m.c * v + m.e); words++; if (Math.min(...X) < 59 || Math.max(...X) > W - 59) bad.push(`${where}: "${s}" runs from ${X.map(Math.round)}`); return real.call(this, s, x, y); };
      px(rest); ok(words > 0, `${where}: no words`); }
  }
  const D = Object.keys(SHOTS).map((shot) => ({ shot, dur: SHOTS[shot].min, ...slots(SHOTS[shot]) })), F = play(D, { W: 1080, H: 1920, world }); ok(Math.abs(F.dur - D.reduce((a, q) => a + q.dur, 0)) < 1e-9 && F.hits.every((h, i) => !i || h.t >= F.hits[i - 1].t) && F.hits.at(-1).t <= F.dur, 'play adds up');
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
