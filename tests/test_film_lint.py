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


    def test_animated_lines_are_not_fake_text(self):
        # V13: an underline drawing on, a strike line and a progress track change width every frame; fake text lines don't
        src = ("<div style={{ height: 8, width: 420 * ramp(f, 10, 16), background: BLUE, borderRadius: 4 }} />\n"
               "<div style={{ height: 6, width: `${s * 100}%`, background: BLUE, borderRadius: 3 }} />\n"
               "<div style={{ height: 10, width: kx - x0, borderRadius: 5, background: BLUE }} />\n")
        fails, _ = film_lint.lint(src, "screen")
        self.assertFalse(any("fake UI" in f for f in fails), fails)
        static = "<div style={{ height: 8, width: 220, borderRadius: 4, background: '#ddd' }} />\n" * 3
        self.assertTrue(any("fake UI" in f for f in film_lint.lint(static, "screen")[0]))

    def test_whoosh_sfx_fails(self):
        for src in ("['whoosh', b(7), 0.4]", "staticFile('sfx/swoosh_02.wav')", 'const s = "swish";'):
            fails, _ = film_lint.lint(src, "f")
            self.assertTrue(any("whoosh" in f for f in fails), (src, fails))

    def test_fresh_project_has_cc0_ui_sounds(self):
        with tempfile.TemporaryDirectory() as t:
            t = Path(t)
            (t / "w.json").write_text(json.dumps({"words": [{"text": "hi", "start": 0, "end": 0.4}],
                                                  "lines": [{"text": "hi", "start": 0, "end": 0.4}]}), encoding="utf-8")
            new_project.make(t / "p", t / "w.json", None, "1080x1920", 30, None, install=False)
            ui = t / "p" / "public" / "sfx" / "ui"
            for name in ("type_1.ogg", "click.ogg", "land.ogg", "notify.ogg", "open.ogg", "hero.ogg", "LICENSE.txt"):
                self.assertTrue((ui / name).is_file(), name)
            self.assertFalse(any("whoosh" in p.name for p in ui.iterdir()))


if __name__ == "__main__":
    unittest.main()
