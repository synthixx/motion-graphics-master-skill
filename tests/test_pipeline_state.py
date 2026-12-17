"""Integration test for the resumable production stage ledger."""
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class PipelineStateTest(unittest.TestCase):
    def test_pipeline_state_selfcheck(self):
        result = subprocess.run(
            [sys.executable, str(ROOT / "scripts" / "pipeline_state.py"), "--selfcheck"],
            cwd=str(ROOT),
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("PASS pipeline state selfcheck", result.stdout)


if __name__ == "__main__":
    unittest.main()
