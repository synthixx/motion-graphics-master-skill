"""V12-4 repair loop: gate failures become classified defects with a fix and a time range; max 2 rounds, then escalate."""
import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "repair.py"
spec = importlib.util.spec_from_file_location("repair", SCRIPT)
rp = importlib.util.module_from_spec(spec)
spec.loader.exec_module(rp)


def report(**gates):
    return {"gates": {k: {"status": "FAIL" if v else "PASS", "output": v or ""} for k, v in gates.items()}}


class Classify(unittest.TestCase):
    def test_all_pass_has_no_defects(self):
        self.assertEqual(rp.parse(report(technical="", rhythm=""), 30), [])

    def test_hold_gets_a_beat_fix(self):
        d = rp.parse(report(rhythm="still=20\nFAIL [ui-promo]: longest hold 3.2s > 0.7s"), 30)
        self.assertEqual([x["kind"] for x in d], ["hold"])
        self.assertIn("beat", d[0]["fix"])

    def test_one_line_with_two_failures_gives_two_defects(self):
        d = rp.parse(report(depth="FAIL [ui-promo]: camera travels in 20% of samples < 35%: the world never moves; "
                                  "parallax in 40% of samples < 60%: everything sits on one plane"), 30)
        self.assertEqual(sorted(x["kind"] for x in d), ["camera", "parallax"])

    def test_times_group_into_ranges(self):
        out = "camera still at: 1.00s, 1.50s, 2.00s, 7.00s\nFAIL [ui-promo]: camera travels in 20% of samples < 35%: the world never moves"
        d = rp.parse(report(depth=out), 30)
        self.assertEqual(d[0]["at"], [[1.0, 2.0], [7.0, 7.0]])
        self.assertEqual(rp.frames(d[0]["at"], 30), "30-60, 210")

    def test_unknown_gate_is_still_a_defect(self):
        d = rp.parse(report(media_rights="licence missing for photo.jpg"), 30)
        self.assertEqual(d[0]["kind"], "other")

    def test_layout_defects_join_the_ledger(self):
        rows = [{"frame": 0, "w": 1080, "h": 1920, "boxes": [
            {"id": "headline", "kind": "text", "x": 10, "y": 900, "w": 500, "h": 100, "vis": 1}]}]
        d = rp.layout_defects(rows, 30)
        self.assertEqual(d[0]["kind"], "safe-area")
        self.assertIn("safe", d[0]["fix"])


class Rounds(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.ledger = Path(self.tmp.name) / "repair.json"

    def tearDown(self):
        self.tmp.cleanup()

    def test_clean_run_exits_zero(self):
        self.assertEqual(rp.step(self.ledger, [])[0], 0)

    def test_two_repair_rounds_then_escalate(self):
        bad = [{"gate": "rhythm", "kind": "hold", "msg": "x", "fix": "y", "at": []}]
        self.assertEqual(rp.step(self.ledger, bad)[0], 1)
        self.assertEqual(rp.step(self.ledger, bad)[0], 1)
        code, led = rp.step(self.ledger, bad)
        self.assertEqual(code, 2)
        self.assertEqual(len(json.loads(self.ledger.read_text(encoding="utf-8"))["rounds"]), 3)
        self.assertEqual(led["rounds"][-1]["status"], "escalate")

    def test_fixed_defects_are_reported_as_fixed(self):
        a = {"gate": "rhythm", "kind": "hold", "msg": "x", "fix": "y", "at": []}
        b = {"gate": "depth", "kind": "camera", "msg": "x", "fix": "y", "at": []}
        rp.step(self.ledger, [a, b])
        _, led = rp.step(self.ledger, [b])
        self.assertEqual(led["rounds"][-1]["fixed"], ["rhythm:hold"])

    def test_cli_selfcheck(self):
        r = subprocess.run([sys.executable, str(SCRIPT), "--selfcheck"], capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)


if __name__ == "__main__":
    unittest.main()
