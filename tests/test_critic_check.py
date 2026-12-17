"""CI coverage for critic_check: evidence-bound scores and the structured repair format (V11 M2)."""
import copy
import importlib.util
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("critic_check", ROOT / "scripts" / "critic_check.py")
cc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cc)


def repair(category="sound", **over):
    r = {"category": category, "location": {"frame": 120, "element": "end card"},
         "cause": "music hits the logo 9 frames late", "fix": "move the hit to frame 111",
         "severity": "major", "regression_checks": ["sync_check render", "mix_check"]}
    r.update(over)
    return r


class CriticCheckTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        render = Path(self.tmp.name) / "draft.mp4"
        render.write_bytes(b"synthetic MP4 placeholder for validator tests" * 100)
        self.report = {
            "render_path": str(render), "render_sha256": cc.sha256_file(render), "repair_round": 0,
            "scores": dict.fromkeys(cc.CATEGORIES, 8),
            "evidence": {c: [{"frame": 30, "observation": "seen"}] for c in cc.CATEGORIES},
        }

    def tearDown(self):
        self.tmp.cleanup()

    def low(self, **scores):
        r = copy.deepcopy(self.report)
        r["scores"].update(scores)
        return r

    def test_passing_report_needs_no_repairs(self):
        self.assertEqual(cc.evaluate(self.report)["decision"], "PASS")

    def test_failing_category_without_repairs_is_invalid(self):
        out = cc.evaluate(self.low(sound=6))
        self.assertEqual(out["decision"], "INVALID")
        self.assertTrue(any("repairs" in e for e in out["errors"]), out["errors"])

    def test_valid_repair_gives_repair(self):
        r = self.low(sound=6)
        r["repairs"] = [repair()]
        self.assertEqual(cc.evaluate(r)["decision"], "REPAIR")

    def test_repair_without_regression_checks_is_invalid(self):
        r = self.low(sound=6)
        r["repairs"] = [repair(regression_checks=[])]
        self.assertEqual(cc.evaluate(r)["decision"], "INVALID")

    def test_repair_must_cover_the_failing_category(self):
        r = self.low(sound=6)
        r["repairs"] = [repair(category="typography")]
        out = cc.evaluate(r)
        self.assertEqual(out["decision"], "INVALID")
        self.assertTrue(any("sound" in e for e in out["errors"]), out["errors"])

    def test_bad_severity_and_location_are_invalid(self):
        r = self.low(sound=6)
        r["repairs"] = [repair(severity="huge")]
        self.assertEqual(cc.evaluate(r)["decision"], "INVALID")
        r["repairs"] = [repair(location={"element": "logo"})]
        self.assertEqual(cc.evaluate(r)["decision"], "INVALID")

    def test_low_average_needs_at_least_one_repair(self):
        r = self.low(**dict.fromkeys(cc.CATEGORIES, 7))
        self.assertEqual(cc.evaluate(r)["decision"], "INVALID")
        r["repairs"] = [repair(category="motion_quality")]
        self.assertEqual(cc.evaluate(r)["decision"], "REPAIR")

    def test_stop_and_disclose_keeps_repairs_for_the_note(self):
        r = self.low(sound=6)
        r["repair_round"] = 2
        r["repairs"] = [repair()]
        self.assertEqual(cc.evaluate(r)["decision"], "STOP_AND_DISCLOSE")


if __name__ == "__main__":
    unittest.main()
