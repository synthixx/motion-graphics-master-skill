"""CI coverage for depth_check: a promo whose camera never travels and whose layers never part reads as flat."""
import importlib.util
import subprocess
import sys
import unittest
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "depth_check.py"


def load():
    spec = importlib.util.spec_from_file_location("depth_check", SCRIPT)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def texture(h=90, w=200, seed=0):
    from numpy.fft import ifft2, fft2
    rng = np.random.default_rng(seed)
    n = rng.uniform(0, 255, (h, w))
    k = np.zeros((h, w)); k[:3, :3] = 1  # blur a little so sub-pixel shifts are measurable
    t = np.real(ifft2(fft2(n) * fft2(k))) / 9
    return t.astype(np.float32)


def view(world, dx, w=160):
    """a 160-px window onto a wider world, moved dx px (camera pan)"""
    return world[:, dx:dx + w]


class DepthCheckTest(unittest.TestCase):
    def setUp(self):
        self.m = load()

    def flags(self, a, b):
        return self.m.pair_flags(self.m.block_shifts(a, b))

    def test_selfcheck(self):
        r = subprocess.run([sys.executable, str(SCRIPT), "--selfcheck"], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("selfcheck ok", r.stdout)

    def test_static_frame_is_neither(self):
        w = texture()
        self.assertEqual(self.flags(view(w, 0), view(w, 0)), (False, False))

    def test_pan_is_camera_not_parallax(self):
        w = texture()
        self.assertEqual(self.flags(view(w, 0), view(w, 3)), (True, False))

    def test_two_speeds_is_parallax(self):
        far, near = texture(seed=1), texture(seed=2)
        a = np.vstack([view(far, 0)[:45], view(near, 0)[45:]])
        b = np.vstack([view(far, 1)[:45], view(near, 4)[45:]])
        self.assertEqual(self.flags(a, b), (True, True))

    def test_moving_gradient_looks_still(self):
        g = np.tile(np.linspace(60, 120, 200, dtype=np.float32)[None, :], (90, 1))
        self.assertEqual(self.flags(view(g, 0), view(g, 3)), (False, False))

    def test_grain_on_a_still_frame_is_not_camera(self):
        rng = np.random.default_rng(5)
        w = texture()
        a = view(w, 0) + rng.uniform(-3, 3, (90, 160)).astype(np.float32)
        b = view(w, 0) + rng.uniform(-3, 3, (90, 160)).astype(np.float32)
        self.assertFalse(self.flags(a, b)[0])

    def test_card_sliding_on_a_still_ground_is_not_camera(self):
        g = np.tile(np.linspace(60, 120, 90, dtype=np.float32)[:, None], (1, 160))
        card = texture(30, 40, seed=3)
        a, b = g.copy(), g.copy()
        a[30:60, 20:60] = card
        b[30:60, 24:64] = card
        self.assertFalse(self.flags(a, b)[0])

    def test_summarize_and_verdict(self):
        m = self.m.summarize([(True, True), (True, False), (False, False), (False, True)])
        self.assertEqual((m["camera_pct"], m["parallax_pct"], m["pairs"]), (50.0, 50.0, 4))
        self.assertEqual(self.m.verdict({"camera_pct": 50.0, "parallax_pct": 70.0, "pairs": 40}, "ui-promo"), [])
        bad = self.m.verdict({"camera_pct": 18.0, "parallax_pct": 40.0, "pairs": 40}, "ui-promo")
        self.assertEqual(len(bad), 2)
        self.assertTrue(any("camera" in b for b in bad))

    def test_too_short_fails_clearly(self):
        bad = self.m.verdict(self.m.summarize([]), "ui-promo")
        self.assertTrue(any("too short" in b for b in bad))


def zoom(world, s, w=160, h=90):
    """the centre of the world scaled by s (camera push-in): blocks move outward in different directions"""
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    cy, cx = h / 2, w / 2
    sy = np.clip(((yy - cy) / s + cy).round().astype(int), 0, world.shape[0] - 1)
    sx = np.clip(((xx - cx) / s + cx).round().astype(int), 0, world.shape[1] - 1)
    return world[sy, sx]


class DirectionTest(unittest.TestCase):
    """V13: a film whose camera only ever slides one way reads as a scroll, not motion graphics"""
    def setUp(self):
        self.m = load()

    def glide(self, a, b):
        return self.m.glide_bin(self.m.block_vectors(a, b))

    def test_pan_is_a_glide(self):
        w = texture()
        self.assertIn(self.glide(view(w, 0), view(w, 3)), (0, 4))

    def test_push_in_is_not_a_glide(self):
        w = texture(seed=4)
        self.assertIsNone(self.glide(zoom(w, 1.0), zoom(w, 1.08)))

    def test_still_is_not_a_glide(self):
        w = texture()
        self.assertIsNone(self.glide(view(w, 0), view(w, 0)))

    def test_one_way_scroll_fails(self):
        m = self.m.summarize([(True, True)] * 20, bins=[2] * 20, fps=4)
        self.assertEqual((m["pan_pct"], m["one_way_pct"], m["longest_glide_s"]), (100.0, 100.0, 5.0))
        bad = " | ".join(self.m.verdict(m, "ui-promo"))
        self.assertIn("one way", bad)
        self.assertIn("glide", bad)

    def test_short_clip_is_not_judged_on_direction(self):
        # 14 moving pairs (a 4 s clip): one sample is 7 %, too coarse for the 20 % one-way limit set on 15 s+ reels
        bins = [0, None, 0, None, 4, None, 0, None, 2, None, None, None, 6, None]
        m = self.m.summarize([(True, True)] * 14, bins=bins, fps=4)
        self.assertEqual(m["one_way_pct"], 21.4)
        self.assertEqual(self.m.verdict(m, "ui-promo"), [])

    def test_varied_camera_passes(self):
        bins = [None, 0, None, 2, None, None, 4, None, None, None] * 2
        m = self.m.summarize([(True, True)] * 20, bins=bins, fps=4)
        self.assertEqual(m["longest_glide_s"], 0.25)
        self.assertEqual(self.m.verdict(m, "ui-promo"), [])


if __name__ == "__main__":
    unittest.main()
