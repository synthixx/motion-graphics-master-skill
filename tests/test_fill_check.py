"""CI coverage for fill_check: how much of the frame the focal content fills (the "small card on a void" look)."""
import importlib.util
import subprocess
import sys
import unittest
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "fill_check.py"


def load():
    spec = importlib.util.spec_from_file_location("fill_check", SCRIPT)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def ground(h, w):
    return np.tile(np.linspace(40, 90, h, dtype=np.float32)[:, None], (1, w))  # soft vertical gradient


def card(frame, w_frac, h_frac):
    f = frame.copy()
    H, W = f.shape
    cw, ch = int(W * w_frac), int(H * h_frac)
    y0, x0 = (H - ch) // 2, (W - cw) // 2
    f[y0:y0 + ch, x0:x0 + cw] = 235
    f[y0 + ch // 3:y0 + ch // 3 + 2, x0 + cw // 8:x0 + cw * 7 // 8] = 30  # a line of 'text' inside
    return f


class FillCheckTest(unittest.TestCase):
    def setUp(self):
        self.m = load()

    def test_selfcheck(self):
        r = subprocess.run([sys.executable, str(SCRIPT), "--selfcheck"], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("selfcheck ok", r.stdout)

    def test_empty_ground_is_zero(self):
        self.assertEqual(self.m.focal_fill(ground(320, 180)), 0.0)

    def test_grain_is_not_content(self):
        rng = np.random.default_rng(1)
        noisy = ground(320, 180) + rng.uniform(-3, 3, (320, 180)).astype(np.float32)
        self.assertEqual(self.m.focal_fill(noisy), 0.0)

    def test_small_card_on_a_void(self):
        self.assertLess(self.m.focal_fill(card(ground(320, 180), 0.2, 0.12)), 0.3)

    def test_wide_card_fills(self):
        self.assertGreater(self.m.focal_fill(card(ground(180, 320), 0.8, 0.5)), 0.7)

    def test_tall_card_counts_its_height(self):
        self.assertGreater(self.m.focal_fill(card(ground(180, 320), 0.2, 0.8)), 0.7)

    def test_summarize(self):
        s = self.m.summarize([0.9, 0.9, 0.2, 0.9])
        self.assertEqual(s["small_pct"], 25.0)
        self.assertEqual(s["samples"], 4)
        self.assertAlmostEqual(s["median_fill"], 0.9)

    def test_verdict(self):
        self.assertEqual(self.m.verdict({"median_fill": 0.85, "small_pct": 5.0}, "ui-promo"), [])
        self.assertTrue(self.m.verdict({"median_fill": 0.5, "small_pct": 5.0}, "ui-promo"))
        self.assertTrue(self.m.verdict({"median_fill": 0.85, "small_pct": 30.0}, "ui-promo"))


if __name__ == "__main__":
    unittest.main()
