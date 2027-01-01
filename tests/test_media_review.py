import subprocess, sys, tempfile, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import media_review


class MediaReviewTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.project = Path(self.tmp.name)
        (self.project / "public").mkdir()
        (self.project / "public" / "clip.mp4").write_bytes(b"clip-v1")

    def tearDown(self):
        self.tmp.cleanup()

    def add(self, **overrides):
        args = dict(project=self.project, file="public/clip.mp4", slot="S1",
                    status="approved", reason="Fits the spoken line",
                    observations=["Subject is clear at target crop"])
        args.update(overrides)
        return media_review.add(**args)

    def test_approval_records_human_observation_and_hash(self):
        r = self.add()
        self.assertEqual(r["status"], "approved")
        self.assertEqual(len(r["sha256"]), 64)
        self.assertEqual(media_review.check(self.project), ([], []))

    def test_approval_without_observation_fails(self):
        with self.assertRaises(ValueError):
            self.add(observations=[])

    def test_rejected_candidate_needs_reason(self):
        with self.assertRaises(ValueError):
            self.add(status="rejected", reason=" ")

    def test_changed_asset_makes_review_stale(self):
        self.add()
        (self.project / "public" / "clip.mp4").write_bytes(b"clip-v2")
        errors, warnings = media_review.check(self.project)
        self.assertEqual(errors, [])
        self.assertTrue(any("review stale" in x for x in warnings))

    def test_missing_asset_is_error(self):
        self.add()
        (self.project / "public" / "clip.mp4").unlink()
        errors, _ = media_review.check(self.project)
        self.assertTrue(any("asset missing" in x for x in errors))

    def test_same_file_slot_is_updated_not_duplicated(self):
        self.add()
        self.add(status="rejected", reason="Wrong season", observations=[])
        rows = media_review.load(media_review.review_path(self.project))["reviews"]
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["status"], "rejected")

    def test_cli_and_selfcheck(self):
        r = subprocess.run([sys.executable, str(ROOT / "scripts/media_review.py"), "--project", str(self.project),
                            "add", "--file", "public/clip.mp4", "--slot", "S2", "--status", "approved",
                            "--reason", "Clear match", "--observation", "Subject visible"],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        r = subprocess.run([sys.executable, str(ROOT / "scripts/media_review.py"), "selfcheck"],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)


if __name__ == "__main__":
    unittest.main()
