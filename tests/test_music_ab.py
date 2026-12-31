import importlib.util
import unittest
from pathlib import Path

spec = importlib.util.spec_from_file_location("music_ab", Path(__file__).resolve().parents[1] / "scripts" / "music_ab.py")
ma = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ma)


class MusicABTests(unittest.TestCase):
    def test_parses_ffmpeg_json(self):
        raw = 'noise\n{\n"input_i": "-20.0",\n"input_tp": "-3.0"\n}\n'
        self.assertEqual(ma.parse_loudnorm(raw)["input_i"], "-20.0")

    def test_recommends_gain_to_target(self):
        r = ma.recommendation({"input_i": "-22", "input_tp": "-4"})
        self.assertEqual(r["suggested_gain_db"], 2.5)
        self.assertFalse(r["target_loudness_reached"])

    def test_true_peak_limits_gain(self):
        r = ma.recommendation({"input_i": "-22", "input_tp": "-0.5"})
        self.assertEqual(r["suggested_gain_db"], -1.0)
        self.assertFalse(r["target_loudness_reached"])

    def test_silence_rejected(self):
        with self.assertRaises(ValueError):
            ma.recommendation({"input_i": "-inf", "input_tp": "-inf"})


if __name__ == "__main__":
    unittest.main()
