"""CI coverage for rhythm_check: stillness, holds, moves and cuts measured from frame differences."""
import importlib.util
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "rhythm_check.py"


def load():
    spec = importlib.util.spec_from_file_location("rhythm_check", SCRIPT)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class RhythmCheckTest(unittest.TestCase):
    def test_selfcheck(self):
        r = subprocess.run([sys.executable, str(SCRIPT), "--selfcheck"], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("selfcheck ok", r.stdout)

    def test_measure_hold_move_cut(self):
        rc = load()
        d = [0.0] * 60 + [2.0] * 59 + [80.0] + [2.0] * 60
        m = rc.measure(d, 60.0)
        self.assertAlmostEqual(m["longest_hold_s"], 1.0, places=2)
        self.assertEqual(m["cuts"], 1)
        self.assertEqual(m["cold_cuts"], 1)
        self.assertAlmostEqual(m["still_pct"], 100 * 60 / 180, places=1)

    def test_motion_masked_cut_is_not_cold(self):
        rc = load()
        d = [2.0] * 10 + [4.0, 8.0, 12.0, 16.0] + [90.0] + [2.0] * 10
        m = rc.measure(d, 60.0)
        self.assertEqual(m["cuts"], 1)
        self.assertEqual(m["cold_cuts"], 0)

    def test_parse_rate_tolerates_ffprobe_trailing_comma(self):
        rc = load()
        self.assertEqual(rc.parse_rate("60/1,"), 60.0)
        self.assertEqual(rc.parse_rate("30000/1001\n"), 30000 / 1001)

    def test_verdict_ui_promo(self):
        rc = load()
        good = {"still_pct": 10, "longest_hold_s": 0.3, "cuts": 3, "cold_cuts": 0, "duration_s": 15, "fps": 60}
        bad = {"still_pct": 60, "longest_hold_s": 2.0, "cuts": 3, "cold_cuts": 3, "duration_s": 15, "fps": 30}
        self.assertEqual(rc.verdict(good, "ui-promo"), [])
        self.assertEqual(len(rc.verdict(bad, "ui-promo")), 4)


if __name__ == "__main__":
    unittest.main()
