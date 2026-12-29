"""ui.js and stage.js: the geometry is sound, and a frame is the same file every time."""
import shutil, subprocess, tempfile, unittest
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
READY = shutil.which("node") and (ROOT / "film/node_modules/three").exists() and (ROOT / "film/node_modules/playwright-core").exists()


@unittest.skipUnless(READY, "run film/start.py doctor --fix first")
class Stage(unittest.TestCase):
    def test_slab_and_samples(self):
        js = """import { slabGeometry, spread } from './film/stage.js'; import assert from 'node:assert';
          const g = slabGeometry(2, 1, .2, .1, .03), p = g.attributes.position, n = g.attributes.normal, i = g.index.array; let v = 0;
          for (let k = 0; k < n.count; k++) assert(Math.abs(Math.hypot(n.getX(k), n.getY(k), n.getZ(k)) - 1) < 1e-5);
          const P = (k) => [p.getX(k), p.getY(k), p.getZ(k)];
          for (let k = 0; k < i.length; k += 3) { const [a, b, c] = [P(i[k]), P(i[k + 1]), P(i[k + 2])]; v += (a[0] * (b[1] * c[2] - b[2] * c[1]) + a[1] * (b[2] * c[0] - b[0] * c[2]) + a[2] * (b[0] * c[1] - b[1] * c[0])) / 6; }
          assert(v > .38 && v < .4, 'closed, every face outward: ' + v);
          assert.deepEqual(spread(64, 1), spread(64, 1)); assert.notDeepEqual(spread(64, 1), spread(64, 2)); assert(spread(64, 3).flat().every((x) => x >= 0 && x < 1));"""
        r = subprocess.run(["node", "--input-type=module", "-e", js], cwd=ROOT, capture_output=True, text=True); self.assertEqual(r.returncode, 0, r.stderr)

    @unittest.skipUnless(shutil.which("ffmpeg"), "needs ffmpeg")
    def test_same_frame_same_file(self):
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "demo"; shutil.copytree(ROOT / "film/stage-demo", f, ignore=shutil.ignore_patterns("out")); seen = []
            for more in ([], ["--still", "2.0", "--workers", "1"]):
                r = subprocess.run(["node", str(ROOT / "film/render.mjs"), str(f), "--scale", "0.2", "--still", "1.75", *more], capture_output=True, text=True, encoding="utf-8"); self.assertEqual(r.returncode, 0, r.stderr); seen.append((f / "out/still_1.75.jpg").read_bytes())
            self.assertEqual(*seen)


if __name__ == "__main__":
    unittest.main()
