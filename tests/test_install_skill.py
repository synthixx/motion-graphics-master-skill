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

    def test_pack_for_the_claude_app(self):
        import tempfile
        import zipfile
        with tempfile.TemporaryDirectory() as d:
            out = Path(d) / "s.skill"
            r = subprocess.run([sys.executable, str(ROOT / "scripts" / "install_skill.py"), "--pack", str(out)], capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stderr)
            zipfile.ZipFile(out).extractall(Path(d) / "x")
            self.assertTrue((Path(d) / "x/SKILL.md").is_file())
            # the packed copy can still start a classic project
            r = subprocess.run([sys.executable, str(Path(d) / "x/scripts/new_project.py"), "--selfcheck"], capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)


if __name__ == "__main__":
    unittest.main()
