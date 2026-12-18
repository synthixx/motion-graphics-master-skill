"""sync_check: a possessive in the voice ("OpenAI's", curly or straight) still matches its plan cue."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import sync_check  # noqa: E402


class Possessive(unittest.TestCase):
    def test_straight_and_curly_possessives_match_the_bare_cue(self):
        self.assertEqual(sync_check.key("OpenAI's"), sync_check.key("OpenAI"))
        self.assertEqual(sync_check.key("OpenAI’s"), sync_check.key("OpenAI"))

    def test_cue_written_with_a_possessive_matches(self):
        self.assertEqual(sync_check.CUE.findall("on 'OpenAI's' → the mark pops"), ["OpenAI"])


if __name__ == "__main__":
    unittest.main()
