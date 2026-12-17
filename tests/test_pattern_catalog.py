"""CI integration test for the semantic creative blueprint catalog."""
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class CreativePatternCatalogTest(unittest.TestCase):
    def test_catalog_and_duplicate_guard(self):
        result = subprocess.run(
            [sys.executable, str(ROOT / "scripts" / "pattern_catalog.py"), "--selfcheck"],
            cwd=str(ROOT),
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("50 blueprints", result.stdout)


if __name__ == "__main__":
    unittest.main()
