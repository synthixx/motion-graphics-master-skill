import json, subprocess, sys, tempfile, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import craft_learning as cl


class CraftLearningTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.project = Path(self.tmp.name) / "project"

    def tearDown(self):
        self.tmp.cleanup()

    def test_lifecycle_and_proposal_is_review_only(self):
        data = cl.load(cl.ledger_path(self.project))
        x = cl.add(data, "typography", "craft", "Headline collides with moving subject",
                   "Reserve a clear motion corridor", "Protect reading order")
        cl.attach(data, x["id"], "human_review", "brief-one", "Two words obscured", "00:03")
        cl.record_test(data, x["id"], "brief-one", "baseline", "Overlap present")
        cl.record_test(data, x["id"], "brief-one", "candidate", "Overlap removed")
        cl.record_test(data, x["id"], "brief-two", "baseline", "Overlap present in second brief")
        cl.record_test(data, x["id"], "brief-two", "candidate", "Overlap removed in second brief")
        cl.attach(data, x["id"], "human_review", "brief-two", "Reviewer confirms reading order")
        cl.decide(data, x["id"], "accepted", "Human reviewer confirms hierarchy across two briefs")
        path = cl.ledger_path(self.project)
        cl.atomic_save(path, data)
        before = path.read_bytes()
        out = cl.proposal(cl.load(path))
        self.assertIn("Reserve a clear motion corridor", out)
        self.assertEqual(path.read_bytes(), before)
        self.assertFalse((ROOT / "SKILL.md").stat().st_size == 0)

    def test_project_scoped_learning_cannot_be_globally_accepted(self):
        data = cl.load(cl.ledger_path(self.project))
        x = cl.add(data, "camera", "project", "Brand asks for locked camera", "Keep camera locked", "Brand rule")
        with self.assertRaises(ValueError):
            cl.decide(data, x["id"], "accepted", "Not a global craft rule")

    def test_acceptance_requires_evidence_and_controlled_arms(self):
        data = cl.load(cl.ledger_path(self.project))
        x = cl.add(data, "motion_physics", "craft", "Object lands", "Use damped settle", "Avoid mechanical stop")
        with self.assertRaises(ValueError):
            cl.decide(data, x["id"], "accepted", "Premature")
        cl.attach(data, x["id"], "human_review", "brief-one", "Baseline felt abrupt")
        cl.record_test(data, x["id"], "brief-one", "candidate", "Smoother")
        cl.record_test(data, x["id"], "brief-one", "baseline", "Abrupt")
        with self.assertRaises(ValueError):
            cl.decide(data, x["id"], "accepted", "Only one brief")
        cl.record_test(data, x["id"], "brief-two", "candidate", "Smoother on second brief")
        cl.record_test(data, x["id"], "brief-two", "baseline", "Abrupt on second brief")
        cl.decide(data, x["id"], "accepted", "Controlled review passed on two briefs")

    def test_unknown_fields_survive_roundtrip(self):
        path = cl.ledger_path(self.project)
        path.parent.mkdir(parents=True)
        path.write_text(json.dumps({"version":1,"future_field":{"x":1},"learnings":[]}),encoding="utf-8")
        data = cl.load(path)
        cl.add(data,"lighting","project","Night scene","Shape key light","Keep face readable")
        cl.atomic_save(path,data)
        self.assertEqual(cl.load(path)["future_field"],{"x":1})

    def test_cli_smoke(self):
        cmd=[sys.executable,str(ROOT/"scripts/craft_learning.py"),"--project",str(self.project)]
        r=subprocess.run(cmd+["add","--domain","composition","--scope","project","--trigger","A title enters","--action","Protect margin","--why","Keep hierarchy"],capture_output=True,text=True)
        self.assertEqual(r.returncode,0,r.stderr)
        r=subprocess.run(cmd+["list"],capture_output=True,text=True)
        self.assertIn("CL-0001",r.stdout)
        r=subprocess.run(cmd+["evidence","CL-0001","--kind","human_review","--film","brief-one","--observation","Reviewer saw improved hierarchy"],capture_output=True,text=True)
        self.assertEqual(r.returncode,0,r.stderr)
        r=subprocess.run(cmd+["test","CL-0001","--brief","brief-one","--arm","baseline","--result","Overlap"],capture_output=True,text=True)
        self.assertEqual(r.returncode,0,r.stderr)

    def test_selfcheck(self):
        r=subprocess.run([sys.executable,str(ROOT/"scripts/craft_learning.py"),"--selfcheck"],capture_output=True,text=True)
        self.assertEqual(r.returncode,0,r.stdout+r.stderr)


if __name__ == "__main__":
    unittest.main()
