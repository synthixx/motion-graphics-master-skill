import importlib.util
import unittest
from pathlib import Path

spec = importlib.util.spec_from_file_location("activity_check", Path(__file__).resolve().parents[1] / "scripts" / "activity_check.py")
ac = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ac)


class ActivityCheckTests(unittest.TestCase):
    def test_identical_frames_are_quiet_not_failure(self):
        frame = bytes([80] * (8 * 8))
        report = ac.analyse_bytes(frame + frame + frame + frame, 8, 8, 1, quiet_seconds=1)
        self.assertEqual(len(report["quiet_passages"]), 1)
        self.assertEqual(report["high_change_bursts"], [])

    def test_large_change_is_reported_as_burst(self):
        a = bytes([0] * 64)
        b = bytes([255] * 64)
        report = ac.analyse_bytes(a + b + a + b, 8, 8, 5, quiet_seconds=10)
        self.assertTrue(report["high_change_bursts"])

    def test_invalid_frame_data_rejected(self):
        with self.assertRaises(ValueError):
            ac.analyse_bytes(b"bad", 8, 8, 5)


if __name__ == "__main__":
    unittest.main()
