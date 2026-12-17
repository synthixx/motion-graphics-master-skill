"""best_of.py: one still per Variant of a Weight-3 shot, side by side, for the critic (V11 M5)."""
import subprocess, sys, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import best_of  # noqa: E402

PLAN = """### B2 · L2 · "x"
- Weight: 2

### B3 · L3 · "It is done."
- Weight: 3
- Variants: a the card shrinks into the bubble; b the bubble swallows the card; C a wipe
- Pick: b — reads in one look
"""


class BestOf(unittest.TestCase):
    def test_labels_from_plan(self):
        self.assertEqual(best_of.labels_from_plan(PLAN, "B3"), ["a", "b", "c"])
        self.assertEqual(best_of.labels_from_plan(PLAN, "B2"), [])
        self.assertEqual(best_of.labels_from_plan(PLAN, "B9"), [])

    def test_commands(self):
        out = Path("out/best")
        c = best_of.commands("Main", "B3", 240, ["a", "b"], out=out)
        self.assertEqual(len(c), 3)
        self.assertEqual(c[0][1:6], ["remotion", "still", "src/index.ts", "Main", str(out / "B3-a.png")])
        self.assertIn("--frame=240", c[0])
        self.assertIn(f"--props={out / 'B3-b.json'}", c[1])
        self.assertEqual(c[2][0], "ffmpeg")
        self.assertIn("hstack=inputs=2", c[2])
        self.assertEqual(c[2][-1], str(out / "B3.png"))
        self.assertEqual([c[2][i + 1] for i, x in enumerate(c[2]) if x == "-i"], [str(out / "B3-a.png"), str(out / "B3-b.png")])

    def test_props(self):
        self.assertEqual(best_of.props("B3", "b"), {"variants": {"B3": "b"}})

    def test_selfcheck(self):
        r = subprocess.run([sys.executable, str(ROOT / "scripts/best_of.py"), "--selfcheck"], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)


if __name__ == "__main__":
    unittest.main()
