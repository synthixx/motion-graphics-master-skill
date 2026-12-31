import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("word_timing", ROOT / "scripts" / "word_timing.py")
wt = importlib.util.module_from_spec(spec)
spec.loader.exec_module(wt)


class WordTimingTests(unittest.TestCase):
    def data(self):
        return {"estimated": False, "words": [
            {"text": "Hello", "start": 0.1, "end": 0.4, "speaker": "A"},
            {"text": "there", "start": 0.5, "end": 0.8},
            {"text": "friend", "start": 0.9, "end": 1.2},
        ]}

    def test_manual_edit_preserves_word_and_extra_fields(self):
        d = wt.set_word(self.data(), 1, 0.46, 0.77)
        self.assertEqual(d["words"][1]["text"], "there")
        self.assertEqual(d["words"][1]["start"], 0.46)
        self.assertEqual(d["words"][0]["speaker"], "A")

    def test_invalid_timing_rejected(self):
        with self.assertRaises(ValueError):
            wt.set_word(self.data(), 1, 0.9, 0.7)

    def test_phrase_group_round_trip(self):
        d = wt.group_words(self.data(), "p1", 0, 2)
        self.assertEqual(d["phrases"][0], {"id": "p1", "start_index": 0, "end_index": 2})
        wt.ungroup_words(d, "p1")
        self.assertNotIn("phrases", d)

    def test_atomic_save_keeps_backup(self):
        with tempfile.TemporaryDirectory() as td:
            path = Path(td) / "words.json"
            path.write_text(json.dumps(self.data()), encoding="utf-8")
            d = wt.set_word(self.data(), 0, 0.12, 0.42)
            wt.atomic_save(path, d)
            wt.atomic_save(path, d)
            self.assertTrue(path.with_suffix(".json.bak").exists())
            self.assertEqual(json.loads(path.read_text())["words"][0]["start"], 0.12)


if __name__ == "__main__":
    unittest.main()
