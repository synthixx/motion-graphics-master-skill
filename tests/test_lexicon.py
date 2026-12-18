import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import lexicon  # noqa: E402

LEX = {"JARVIS": {"spoken": "Jarvis", "say": "JAR-vis"}}


class LexiconTest(unittest.TestCase):
    def test_unknown_all_caps_word_fails(self):
        problems = lexicon.check(["Is AI becoming Tony Stark's JARVIS?"], {})
        self.assertEqual([p["word"] for p in problems], ["JARVIS"])

    def test_known_initialisms_and_lexicon_words_pass(self):
        self.assertEqual(lexicon.check(["The AI uses an API on a PC.", "Meet JARVIS."], LEX), [])

    def test_spoken_text_replaces_display_words_keeping_word_count(self):
        line = "We're getting closer to our own JARVIS-style assistant, JARVIS."
        spoken = lexicon.spoken_line(line, LEX)
        self.assertEqual(spoken, "We're getting closer to our own Jarvis-style assistant, Jarvis.")
        self.assertEqual(len(line.split()), len(spoken.split()))

    def test_letter_by_letter_reading_is_caught_in_the_voice(self):
        words = [{"text": t} for t in ["Tony", "Stark's", "J", "A", "R", "V", "I", "S"]]
        self.assertEqual(lexicon.spelled_out(words, ["JARVIS"]), ["JARVIS"])
        words_ok = [{"text": t} for t in ["Tony", "Stark's", "Jarvis?"]]
        self.assertEqual(lexicon.spelled_out(words_ok, ["JARVIS"]), [])

    def test_cli_writes_tts_file_and_fails_unknown_caps(self):
        with tempfile.TemporaryDirectory() as d:
            d = Path(d)
            (d / "script.txt").write_text("Is AI becoming Tony Stark's JARVIS?\n", encoding="utf-8")
            r = subprocess.run([sys.executable, str(ROOT / "scripts/lexicon.py"), "check", str(d / "script.txt")],
                               capture_output=True, text=True)
            self.assertEqual(r.returncode, 1)
            self.assertIn("JARVIS", r.stdout)
            (d / "lexicon.json").write_text(json.dumps(LEX), encoding="utf-8")
            r = subprocess.run([sys.executable, str(ROOT / "scripts/lexicon.py"), "speak", str(d / "script.txt"),
                                "--lexicon", str(d / "lexicon.json"), "--out", str(d / "tts.txt")],
                               capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            self.assertEqual((d / "tts.txt").read_text(encoding="utf-8").strip(), "Is AI becoming Tony Stark's Jarvis?")


if __name__ == "__main__":
    unittest.main()
