"""variety_check.py: a film that keeps one layout scores far above one that does not, on plain and on textured grounds."""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import variety_check as V  # noqa: E402

W, H, FPS = 180, 320, 8
ONE = [(20, 20, 140, 40), (30, 90, 120, 130)]                       # a headline over an object, as x, y, w, h
SIX = [[(20, 20, 140, 40), (30, 90, 120, 130)], [(0, 220, 180, 100)], [(20, 30, 50, 260)], [(110, 140, 60, 60)],
       [(x, y, 20, 20) for x in range(8, 170, 34) for y in range(8, 310, 40)], [(0, 0, 90, 320)]]


def clip(path, layouts, texture, seconds=1.5, w=W, h=H):
    rng, frames = np.random.default_rng(4), []
    ground = 225 + (rng.normal(0, 9, (h, w, 1)) if texture else 0) * np.ones((h, w, 3))
    for i, boxes in enumerate(layouts):
        f = ground.copy()
        for x, y, bw, bh in boxes:
            f[y:y + bh, x:x + bw] = [40 + 25 * i, 60, 200 - 25 * i]
            f[y + 6:y + bh - 6:12, x + 5:x + bw - 5] = 250      # rows, as in text
        frames += [np.clip(f, 0, 255).astype(np.uint8)] * max(1, round(seconds * FPS))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-r", str(FPS), "-i", "-",
                    "-pix_fmt", "yuv420p", "-crf", "20", str(path)], input=b"".join(f.tobytes() for f in frames), check=True)


class Variety(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.dir.cleanup)
        self.p = Path(self.dir.name) / "a film.mp4"

    def test_one_layout_scores_far_above_six(self):
        for texture in (False, True):
            with self.subTest(texture=texture):
                clip(self.p, [ONE] * 6, texture)
                same = V.measure(self.p)
                clip(self.p, SIX, texture)
                six = V.measure(self.p)
                self.assertGreaterEqual(same["share"] - six["share"], 40, (same, six))
                self.assertIn("NOTE", V.note(same))
                self.assertNotIn("NOTE", V.note(six))
                self.assertEqual(six["pictures"], 6)

    def test_wide_films_too(self):
        turn = [[(y, x, h, w) for x, y, w, h in boxes] for boxes in SIX]
        clip(self.p, turn, True, w=H, h=W)
        self.assertLess(V.measure(self.p)["share"], 40)

    def test_one_long_still_is_one_picture(self):
        clip(self.p, [ONE], True, 5)
        self.assertEqual(V.measure(self.p)["pictures"], 1)
        clip(self.p, [[]], False, 3)
        self.assertEqual(V.measure(self.p)["pictures"], 1)       # an empty ground is a picture, not a crash

    def test_it_names_the_seconds(self):
        clip(self.p, [ONE, SIX[1], ONE, SIX[2], ONE], True, 2)
        m = V.measure(self.p)
        self.assertEqual([round(a) for a, _ in m["times"]], [0, 4, 8])

    def run_it(self, *a):
        return subprocess.run([sys.executable, str(ROOT / "scripts/variety_check.py"), *map(str, a)], capture_output=True, text=True, encoding="utf-8")

    def test_too_short_or_missing_says_so(self):
        clip(self.p, [ONE], False, .25)
        r = self.run_it(self.p)
        self.assertEqual(r.returncode, 2)
        self.assertIn("too short", r.stderr)
        r = self.run_it(self.p.with_name("none.mp4"))
        self.assertEqual(r.returncode, 2)
        self.assertNotIn("Traceback", r.stderr)

    def test_a_note_is_never_a_failure(self):
        clip(self.p, [ONE] * 6, False)
        r = self.run_it(self.p)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("NOTE", r.stdout)


if __name__ == "__main__":
    unittest.main()
