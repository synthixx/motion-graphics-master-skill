"""voice_check: a Kokoro sibilant tail just after Whisper's early word end is the word, not a glitch (V12)."""
import importlib.util
import unittest
from pathlib import Path

spec = importlib.util.spec_from_file_location("voice_check", Path(__file__).resolve().parents[1] / "scripts" / "voice_check.py")
vc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(vc)
WS = [{"text": "instructions,", "start": 12.06, "end": 12.62}, {"text": "AI", "start": 13.22, "end": 13.42}]


class Sibilant(unittest.TestCase):
    def test_tail_of_a_word_ending_in_s_is_sibilant(self):
        self.assertEqual(vc.classify([(12.68, 12.86, "BURST")], WS)[0][2], "sibilant")

    def test_burst_in_the_pause_still_fails(self):
        self.assertEqual(vc.classify([(12.90, 13.10, "BURST")], WS)[0][2], "BURST")

    def test_tail_rule_needs_a_word_that_ends_in_a_sibilant(self):
        ws = [{"text": "really", "start": 1.0, "end": 1.4}]
        self.assertEqual(vc.classify([(1.48, 1.62, "BURST")], ws)[0][2], "BURST")


if __name__ == "__main__":
    unittest.main()
