"""Integration test for the curated Agent Skills installer."""
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class InstallerSelfCheck(unittest.TestCase):
    def test_curated_installer(self):
        result = subprocess.run(
            [sys.executable, str(ROOT / "scripts" / "install_skill.py"), "--selfcheck"],
            cwd=str(ROOT),
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("PASS install_skill.py selfcheck", result.stdout)


if __name__ == "__main__":
    unittest.main()
