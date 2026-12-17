"""CI coverage for the conservative visible-copy film linter."""
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

class FilmLintTest(unittest.TestCase):
    def test_selfcheck(self):
        result = subprocess.run(
            [sys.executable, str(ROOT / "scripts" / "film_lint.py"), "--selfcheck"],
            cwd=str(ROOT), capture_output=True, text=True, check=False,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("PASS film_lint selfcheck", result.stdout)

if __name__ == "__main__":
    unittest.main()
