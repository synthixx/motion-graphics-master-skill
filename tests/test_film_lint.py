"""CI coverage for the conservative visible-copy film linter."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import film_lint  # noqa: E402
import new_project  # noqa: E402


class FilmLintTest(unittest.TestCase):
    def test_selfcheck(self):
        result = subprocess.run(
            [sys.executable, str(ROOT / "scripts" / "film_lint.py"), "--selfcheck"],
            cwd=str(ROOT), capture_output=True, text=True, check=False,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("selfcheck ok", result.stdout)

    def test_fresh_project_passes(self):
        # the kit is copied flat into src/; it is library code, like src/moves/
        with tempfile.TemporaryDirectory() as t:
            t = Path(t)
            (t / "w.json").write_text(json.dumps({"words": [{"text": "hi", "start": 0, "end": 0.4}],
                                                  "lines": [{"text": "hi", "start": 0, "end": 0.4}]}), encoding="utf-8")
            new_project.make(t / "p", t / "w.json", None, "1080x1920", 30, None, install=False)
            r = subprocess.run([sys.executable, str(ROOT / "scripts" / "film_lint.py"), str(t / "p")],
                               capture_output=True, text=True, encoding="utf-8")
            self.assertEqual(r.returncode, 0, r.stdout)

    def test_fake_ui_bars_fail(self):
        bar = "<div style={{ height: 6, borderRadius: 8, background: '#ccc' }} />\n"
        fails, _ = film_lint.lint(bar * 3, "screen")
        self.assertTrue(any("fake UI" in f for f in fails), fails)

    def test_progress_bar_and_divider_pass(self):
        src = ("<div style={{ height: 6, borderRadius: 8, background: accent, width: `${p * 100}%` }} />\n"
               "<div style={{ height: 1, background: '#ddd' }} />\n"
               "<div style={{ height: 4, borderRadius: 2, background: ink }} />\n")
        fails, _ = film_lint.lint(src, "screen")
        self.assertFalse(any("fake UI" in f for f in fails), fails)


if __name__ == "__main__":
    unittest.main()
