"""align.py: a hyphenated script word the voice says as two words ("open-source", "JARVIS-style") still aligns (V12)."""
import importlib.util
import unittest
from pathlib import Path

spec = importlib.util.spec_from_file_location("align", Path(__file__).resolve().parents[1] / "scripts" / "align.py")
al = importlib.util.module_from_spec(spec)
spec.loader.exec_module(al)


def w(text, start):
    return {"text": text, "start": start, "end": start + 0.2}


class Hyphens(unittest.TestCase):
    def test_two_spoken_words_match_one_hyphenated_script_word(self):
        heard = [w("an", 0), w("open", 0.2), w("source", 0.4), w("project", 0.6)]
        words, lines, rep = al.align_script(heard, ["an open-source project"])
        self.assertEqual(rep["missing_script_words"], [])
        self.assertEqual([x["text"] for x in words], ["an", "open-source", "project"])
        self.assertAlmostEqual(words[1]["start"], 0.2)
        self.assertAlmostEqual(words[1]["end"], 0.6)

    def test_display_spelling_comes_back_after_a_lexicon_swap(self):
        heard = [w("our", 0), w("Jarvis", 0.2), w("style", 0.4), w("assistant", 0.6)]
        words, _, rep = al.align_script(heard, ["our JARVIS-style assistant"])
        self.assertEqual(rep["coverage"], 1.0)
        self.assertEqual(words[1]["text"], "JARVIS-style")

    def test_unrelated_neighbours_are_not_merged(self):
        heard = [w("open", 0), w("the", 0.2), w("source", 0.4)]
        words, _, _ = al.align_script(heard, ["open the source"])
        self.assertEqual(len(words), 3)


if __name__ == "__main__":
    unittest.main()
