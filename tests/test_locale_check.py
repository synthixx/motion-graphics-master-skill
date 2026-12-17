"""locale_check.py: Urdu/Arabic-script films need rtl, a font with the glyphs, and whole-run text (V11 M6)."""
import json, subprocess, sys, tempfile, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import locale_check  # noqa: E402

URDU_OK = """import React from 'react';
export const Film = () => <div dir="rtl" style={{ fontFamily: 'Noto Nastaliq Urdu' }}>سلام دنیا</div>;
"""


class LocaleCheck(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.p = Path(self.tmp.name)
        (self.p / "src").mkdir()
        (self.p / "public/fonts").mkdir(parents=True)

    def tearDown(self):
        self.tmp.cleanup()

    def film(self, code, name="Film.tsx"):
        (self.p / "src" / name).write_text(code, encoding="utf-8")

    def test_english_only_no_demands(self):
        self.film("export const Film = () => <h1 style={{ letterSpacing: '0.1em' }}>{'Ship it'.split('')}</h1>;\n")
        self.assertEqual(locale_check.check(self.p), ([], []))

    def test_correct_urdu_passes(self):
        self.film(URDU_OK)
        self.assertEqual(locale_check.check(self.p)[0], [])

    def test_urdu_without_rtl(self):
        self.film(URDU_OK.replace(' dir="rtl"', ""))
        e = " | ".join(locale_check.check(self.p)[0])
        self.assertIn("src/Film.tsx", e)
        self.assertIn("rtl", e)

    def test_urdu_without_font(self):
        self.film(URDU_OK.replace("Noto Nastaliq Urdu", "Inter"))
        e = " | ".join(locale_check.check(self.p)[0])
        self.assertIn("Noto Nastaliq Urdu", e)
        (self.p / "public/fonts/NotoNaskhArabic-Regular.ttf").write_bytes(b"x")  # a font file in the project also counts
        self.assertEqual(locale_check.check(self.p)[0], [])

    def test_letter_split_fails(self):
        self.film(URDU_OK.replace("سلام دنیا</div>", "{'سلام'.split('').map((c) => <span>{c}</span>)}</div>"))
        self.assertIn("split", " | ".join(locale_check.check(self.p)[0]))

    def test_letter_spacing_warns(self):
        self.film(URDU_OK.replace("fontFamily", "letterSpacing: '0.05em', fontFamily"))
        self.assertIn("letterSpacing", " | ".join(locale_check.check(self.p)[1]))

    def test_urdu_words_json_needs_rtl_and_font(self):
        self.film("export const Film = () => <Captions words={words} />;\n")
        (self.p / "public/audio").mkdir(parents=True)
        (self.p / "public/audio/words.json").write_text(json.dumps({"words": [{"text": "سلام"}]}, ensure_ascii=False), encoding="utf-8")
        e = " | ".join(locale_check.check(self.p)[0])
        self.assertIn("Noto Nastaliq Urdu", e)

    def test_kit_copies_skipped(self):
        self.film(URDU_OK)
        self.film("export const x = 'سلام'.split('');\n", name="ui.tsx")  # same name as assets/kit/ui.tsx
        self.assertEqual(locale_check.check(self.p)[0], [])

    def test_selfcheck(self):
        r = subprocess.run([sys.executable, str(ROOT / "scripts/locale_check.py"), "--selfcheck"], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)


if __name__ == "__main__":
    unittest.main()
