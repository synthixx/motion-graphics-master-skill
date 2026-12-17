"""beats.py energy map: low/mid/high sections + peak (V11 M4)."""
import subprocess, sys, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
try:
    import beats  # needs numpy
except ImportError:  # pragma: no cover
    beats = None


@unittest.skipIf(beats is None, "numpy not installed")
class EnergyMap(unittest.TestCase):
    def test_quiet_then_loud(self):
        m = beats.energy_map([0.02] * 8 + [0.2] * 12)
        s = m["sections"]
        self.assertEqual(s[0]["level"], "low")
        self.assertTrue(7 <= s[0]["end"] <= 9, s)
        self.assertEqual(s[-1]["level"], "high")
        self.assertEqual((s[0]["start"], s[-1]["end"]), (0, 20))
        self.assertGreaterEqual(m["peak"], 8)

    def test_silence_no_crash(self):
        m = beats.energy_map([0.0] * 10)
        self.assertEqual(len(m["sections"]), 1)
        self.assertEqual(beats.energy_map([])["sections"], [])

    def test_short_runs_merge(self):
        rms = [0.1] * 10
        rms[5] = 0.4  # a one-second hit in a flat bed is not a section
        self.assertEqual(len(beats.energy_map(rms)["sections"]), 1)
        rms = [0.1] * 3 + [0.3] + [0.1] * 2 + [0.3] * 6  # a 1-s blip then a real lift: no section under 2 s, no gaps
        s = beats.energy_map(rms)["sections"]
        self.assertTrue(all(x["end"] - x["start"] >= 2 for x in s), s)
        self.assertTrue(all(a["end"] == b["start"] for a, b in zip(s, s[1:])), s)
        self.assertEqual(s[-1]["level"], "high")

    def test_selfcheck(self):
        r = subprocess.run([sys.executable, str(ROOT / "scripts/beats.py"), "--selfcheck"], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)


if __name__ == "__main__":
    unittest.main()
