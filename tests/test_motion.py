"""Choreography helpers (V16): order, weight, arcs and anticipation keep their promises."""
import shutil
import subprocess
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


if __name__ == "__main__":
    unittest.main()
