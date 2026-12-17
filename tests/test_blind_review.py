"""benchmark/blind_review.py: the V11 rule (new picked on >= 3 of the 4 briefs) (V11 M6)."""
import subprocess, sys, tempfile, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "benchmark"))
import blind_review as br  # noqa: E402

BRIEFS = ("02-promo", "03-explainer", "04-kinetic-type", "05-data")


class V11Rule(unittest.TestCase):
    def results(self, new_on):
        t = Path(tempfile.mkdtemp())
        for a in ("old", "new"):
            (t / "runs" / a).mkdir(parents=True)
            for b in BRIEFS:
                (t / "runs" / a / f"{b}.mp4").write_bytes(a.encode())
        key = br.build(t / "runs", t / "review", seed=3)
        lines = [f"{b}: {[l for l, a in key[b].items() if a == ('new' if b in new_on else 'old')][0]} (why)" for b in BRIEFS]
        (t / "results.md").write_text("\n".join(lines), encoding="utf-8")
        return t

    def test_verdict(self):
        self.assertEqual(br.verdict({"new": 3, "old": 1}, 4, 3), "PASS: new picked on 3/4 briefs (need 3)")
        self.assertEqual(br.verdict({"new": 2, "old": 2}, 4, 3), "FAIL: new picked on 2/4 briefs (need 3)")

    def test_cli_need(self):
        t = self.results(BRIEFS[:3])
        r = subprocess.run([sys.executable, str(ROOT / "benchmark/blind_review.py"), "--score", str(t / "review"),
                            str(t / "results.md"), "--need", "3"], capture_output=True, text=True)
        self.assertIn("PASS: new picked on 3/4", r.stdout)
        self.assertEqual(r.returncode, 0)
        t = self.results(BRIEFS[:2])
        r = subprocess.run([sys.executable, str(ROOT / "benchmark/blind_review.py"), "--score", str(t / "review"),
                            str(t / "results.md"), "--need", "3"], capture_output=True, text=True)
        self.assertIn("FAIL: new picked on 2/4", r.stdout)
        self.assertEqual(r.returncode, 1)

    def test_selfcheck(self):
        r = subprocess.run([sys.executable, str(ROOT / "benchmark/blind_review.py"), "--selfcheck"], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)


if __name__ == "__main__":
    unittest.main()
