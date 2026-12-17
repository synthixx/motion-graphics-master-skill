"""CI coverage for release_gate: technical and creative verdicts are reported separately and both must pass."""
import importlib.util
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("release_gate", ROOT / "scripts" / "release_gate.py")
rg = importlib.util.module_from_spec(spec)
spec.loader.exec_module(rg)


def g(status):
    return {"status": status}


class ReleaseGateTest(unittest.TestCase):
    def test_both_pass(self):
        v = rg.verdicts({"technical": g("PASS"), "sync": g("PASS"), "independent_critic": g("PASS")})
        self.assertEqual(v, {"technical": "PASS", "creative": "PASS"})

    def test_missing_critic_is_creative_not_run(self):
        v = rg.verdicts({"technical": g("PASS"), "independent_critic": g("NOT_RUN")})
        self.assertEqual(v, {"technical": "PASS", "creative": "NOT_RUN"})

    def test_worst_technical_gate_wins(self):
        v = rg.verdicts({"technical": g("REVIEW"), "sync": g("NOT_RUN"), "audio_mix": g("FAIL"), "independent_critic": g("PASS")})
        self.assertEqual(v["technical"], "FAIL")
        v = rg.verdicts({"technical": g("REVIEW"), "sync": g("NOT_RUN"), "independent_critic": g("PASS")})
        self.assertEqual(v["technical"], "REVIEW")

    def test_no_profile_adds_no_eye_gates(self):
        self.assertEqual(rg.eye_gates(None, Path("missing.mp4"), Path(".")), {})

    def test_profile_on_missing_render_fails_both_eye_gates(self):
        with tempfile.TemporaryDirectory() as t:
            gates = rg.eye_gates("ui-promo", Path(t) / "missing.mp4", Path(t))
        self.assertEqual(sorted(gates), ["fill", "rhythm"])
        self.assertTrue(all(x["status"] == "FAIL" for x in gates.values()))


if __name__ == "__main__":
    unittest.main()
