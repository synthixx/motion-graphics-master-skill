"""Multi-format re-composition (V11 M6): new_project --formats + format_check (a crop is not a re-composition)."""
import json, subprocess, sys, tempfile, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
try:
    import numpy as np
    import format_check
except ImportError:  # pragma: no cover
    np = None
import new_project


@unittest.skipIf(np is None, "numpy not installed")
class CropScore(unittest.TestCase):
    def wide(self):
        rng = np.random.default_rng(1)
        return rng.random((90, 160)).repeat(2, 0).repeat(2, 1)  # 180 x 320, blocky detail

    def test_centre_crop_is_caught(self):
        w = self.wide()
        narrow = w[:, 160 - 51:160 + 51]  # the 9:16 middle of a 16:9 frame
        self.assertGreater(format_check.crop_score(narrow, w), 0.95)

    def test_relaid_out_passes(self):
        w = self.wide()
        narrow = np.random.default_rng(7).random((160, 90))
        self.assertLess(format_check.crop_score(narrow, w), 0.5)

    def test_decode_sizes_share_scale(self):
        # the wide film is decoded at the narrow film's height, so its centre crop has the narrow film's pixel scale
        self.assertEqual(format_check.decode_sizes((1080, 1920), (1920, 1080)), ((180, 320), (568, 320)))
        self.assertEqual(format_check.decode_sizes((1080, 1080), (1920, 1080)), ((180, 180), (320, 180)))

    def test_flat_frames_score_zero(self):
        self.assertEqual(format_check.crop_score(np.ones((160, 90)), np.ones((90, 160))), 0.0)

    def test_verdict(self):
        self.assertEqual(format_check.verdict([0.97, 0.95, 0.2]), "FAIL")
        self.assertEqual(format_check.verdict([0.3, 0.95, 0.2]), "PASS")

    def test_selfcheck(self):
        r = subprocess.run([sys.executable, str(ROOT / "scripts/format_check.py"), "--selfcheck"], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)


class Formats(unittest.TestCase):
    def test_sizes(self):
        self.assertEqual(new_project.formats("16x9, 1x1,4x5"), [("16x9", 1920, 1080), ("1x1", 1080, 1080), ("4x5", 1080, 1350)])
        with self.assertRaises(ValueError):
            new_project.formats("21x9")

    def test_root_registers_each_format(self):
        with tempfile.TemporaryDirectory() as t:
            t = Path(t)
            (t / "w.json").write_text(json.dumps({"words": [{"text": "hi", "start": 0, "end": 0.4}],
                                                  "lines": [{"text": "hi", "start": 0, "end": 0.4}]}), encoding="utf-8")
            new_project.make(t / "p", t / "w.json", None, "1080x1920", 30, None, install=False, formats=new_project.formats("16x9,1x1"))
            r = (t / "p/src/Root.tsx").read_text(encoding="utf-8")
            self.assertIn('id="Main"', r)
            self.assertIn('id="Main-16x9" component={Main} durationInFrames={TOTAL} fps={FPS} width={1920} height={1080}', r)
            self.assertIn('id="Main-1x1"', r)


if __name__ == "__main__":
    unittest.main()
