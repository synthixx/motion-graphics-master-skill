import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import gates  # noqa: E402


class GatePlanTest(unittest.TestCase):
    def project(self, *files):
        root = Path(tempfile.mkdtemp())
        for f in files:
            (root / f).parent.mkdir(parents=True, exist_ok=True)
            (root / f).write_text("x", encoding="utf-8")
        return root

    def names(self, root, **kw):
        return [name for name, _ in gates.plan(root, root / "out/preview.mp4", **kw)]

    def test_video_only_runs_the_picture_and_sound_gates(self):
        root = self.project("out/preview.mp4")
        self.assertEqual(self.names(root), ["mix", "motion", "smooth", "accessibility"])

    def test_profile_adds_rhythm_fill_depth(self):
        root = self.project("out/preview.mp4")
        self.assertEqual(self.names(root, profile="ui-promo")[-3:], ["rhythm", "fill", "depth"])

    def test_project_files_switch_on_layout_sync_lint_plan(self):
        root = self.project("out/preview.mp4", "out/layout.jsonl", "plan.md", "script.txt",
                            "public/audio/words.json", "src/Film.tsx")
        names = self.names(root)
        for gate in ("layout", "sync", "film_lint", "plan"):
            self.assertIn(gate, names)

    def test_captions_flag_reaches_a11y(self):
        root = self.project("out/preview.mp4")
        cmd = dict(gates.plan(root, root / "out/preview.mp4", captions=True))["accessibility"]
        self.assertIn("--captions", cmd)

    def test_missing_video_fails_without_running(self):
        root = self.project()
        report = gates.run_all(root, root / "out/preview.mp4")
        self.assertEqual(report["gates"]["render"]["status"], "FAIL")


if __name__ == "__main__":
    unittest.main()
