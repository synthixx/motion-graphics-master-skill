"""Regression tests for the blind A/B/C film-review harness."""
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class BlindReviewHarnessTests(unittest.TestCase):
    def test_blind_review_selfcheck(self):
        result = subprocess.run(
            [sys.executable, str(ROOT / "benchmark" / "blind_review.py"), "--selfcheck"],
            cwd=str(ROOT), capture_output=True, text=True, check=False,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("selfcheck ok", result.stdout)


if __name__ == "__main__":
    unittest.main()
