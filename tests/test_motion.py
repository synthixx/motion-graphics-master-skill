"""Choreography helpers (V16): order, weight, arcs and anticipation keep their promises."""
import shutil
import statistics
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def node(js):
    return subprocess.run(["node", "--input-type=module", "-e", js], cwd=ROOT, capture_output=True, text=True)


@unittest.skipUnless(shutil.which("node"), "node not installed")
class Choreography(unittest.TestCase):
    def test_helpers(self):
        r = node("""import { cascade, arc, anticipate, WEIGHT, curve } from './film/film.js';
          const ok = (v, m) => { if (!v) throw new Error(m); };
          const c = cascade(6, 1);
          ok(c[0] === 1 && c.every((v, i) => !i || v > c[i - 1]), 'in order');
          const gaps = c.slice(1).map((v, i) => v - c[i]);
          ok(new Set(gaps.map((x) => x.toFixed(4))).size > 1 && gaps.every((x) => x >= .065 - 1e-9 && x <= .135 + 1e-9), 'uneven, within the spread');
          ok(String(cascade(6, 1)) === String(c), 'same every time');
          const p = (t) => arc(t, 0, 1, [0, 0], [1000, 0], { bend: .12, ease: 'linear' });
          ok(p(0)[1] === 0 && p(1)[0] === 1000 && Math.abs(Math.abs(p(.5)[1]) - 120) < 3, 'bends by 12 % of the way');
          ok(arc(.5, 0, 1, [1000, 0], [0, 0])[1] < 0, 'a thrown thing goes up on the way back too');
          const a = (t) => anticipate(t, 1, .5);
          const low = Math.min(...Array.from({ length: 200 }, (_, i) => a(.9 + i * .003)));
          ok(a(.9) === 0 && Math.abs(low + .05) < .006 && a(1.5) === 1, 'gathers, then arrives');
          ok(WEIGHT.light[0] < WEIGHT.card[0] && WEIGHT.card[0] < WEIGHT.heavy[0] && Object.values(WEIGHT).every(([, e]) => curve[e]), 'heavier is slower');""")
        self.assertEqual(r.returncode, 0, r.stderr)


@unittest.skipUnless(shutil.which("ffmpeg") and (ROOT / "film/node_modules/playwright-core").exists(), "run film/start.py doctor --fix first")
class Grounds(unittest.TestCase):
    def test_light_textured_and_all_different(self):
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / "film.mjs").write_text("""import { GROUNDS, ground, PAD } from '/lib/grounds.js'; const N = Object.keys(GROUNDS), G = [];
              if (N.join() !== 'paper,cloth,tin,plaster,board,daylight') throw new Error('six grounds, by these names');
              export default { w: 1080, h: 1920, fps: 30, dur: 6, grain: 0, load() { N.forEach((n) => G.push(ground(n, 1080, 1920))); }, draw(g, t) { g.drawImage(G[Math.min(5, Math.floor(t))], -PAD, -PAD); } };""", encoding="utf-8")
            r = subprocess.run(["node", str(ROOT / "film/render.mjs"), d, "--scale", "0.25", *[a for i in range(6) for a in ("--still", str(i))]], capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stderr)
            means = []
            for i in range(6):
                raw = subprocess.run(["ffmpeg", "-v", "error", "-i", f"{d}/out/still_{i}.00.jpg", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
                R, G, B = raw[0::3], raw[1::3], raw[2::3]
                light = [.299 * a + .587 * b + .114 * c for a, b, c in zip(R, G, B)]
                with self.subTest(ground=i):
                    self.assertGreaterEqual(statistics.fmean(light), 190); dev = statistics.pstdev(light)
                    self.assertGreaterEqual(dev, 2, "flat"); self.assertLessEqual(dev, 22, "busy")
                means.append([statistics.fmean(c) for c in (R, G, B)])
            for i in range(6):
                for j in range(i):
                    self.assertGreater(max(abs(a - b) for a, b in zip(means[i], means[j])), 6, f"{i} and {j} look alike")


if __name__ == "__main__":
    unittest.main()
