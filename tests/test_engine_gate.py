"""The Synthixx engine never builds or renders a video the user has not approved.

Order: storyboard.md written and approved -> live preview watched and approved -> mp4 encode.
Any edit after an approval makes that approval stale.
"""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from engine import ENGINE, installed  # noqa: E402  the Studio wherever setup put it
APPROVALS = ENGINE / "cinema/lib/approvals.mjs"
MAKE = ENGINE / "cinema/make.mjs"
ENGINE_PY = ROOT / "scripts/engine.py"

STORYBOARD = "# Storyboard\n\n" + "\n\n".join(
    f"## Scene {i}\nWhat is on screen, which real asset, which camera move, which beat.\n" * 2 for i in (1, 2)
)


def node(*args):
    r = subprocess.run(["node", *map(str, args)], capture_output=True, text=True)
    return r.returncode, r.stdout + r.stderr


def project(storyboard=True):
    d = Path(tempfile.mkdtemp())
    (d / "script.txt").write_text("One. Two.", encoding="utf-8")
    (d / "video.json").write_text(json.dumps({"format": "9:16", "scenes": [
        {"piece": "title", "label": "a"}, {"piece": "cta", "label": "b"}]}), encoding="utf-8")
    if storyboard:
        (d / "storyboard.md").write_text(STORYBOARD, encoding="utf-8")
    (d / "build").mkdir()
    (d / "build/index.html").write_text("<html></html>", encoding="utf-8")
    return d


def status(d):
    return json.loads(node(APPROVALS, "status", d)[1])


@unittest.skipUnless(installed(), "engine not installed: python scripts/engine.py setup")
class ApprovalTest(unittest.TestCase):
    def test_fresh_project_has_no_approvals(self):
        s = status(project())
        self.assertFalse(s["storyboard"]["ok"])
        self.assertFalse(s["preview"]["ok"])

    def test_storyboard_needs_the_written_document(self):
        code, out = node(APPROVALS, "approve", project(storyboard=False), "storyboard", "--said", "ok")
        self.assertNotEqual(code, 0)
        self.assertIn("storyboard.md", out)

    def test_storyboard_needs_one_heading_per_scene(self):
        d = project()
        (d / "storyboard.md").write_text("# Storyboard\n\n## Scene 1\n" + "x" * 300, encoding="utf-8")
        self.assertNotEqual(node(APPROVALS, "approve", d, "storyboard", "--said", "ok")[0], 0)

    def test_approval_needs_the_users_words(self):
        self.assertNotEqual(node(APPROVALS, "approve", project(), "storyboard")[0], 0)

    def test_preview_cannot_be_approved_before_the_storyboard(self):
        code, out = node(APPROVALS, "approve", project(), "preview", "--said", "ok")
        self.assertNotEqual(code, 0)
        self.assertIn("storyboard", out)

    def test_both_approvals_unlock_the_render(self):
        d = project()
        self.assertEqual(node(APPROVALS, "approve", d, "storyboard", "--said", "storyboard theek hai")[0], 0)
        self.assertEqual(node(APPROVALS, "approve", d, "preview", "--said", "video dekh li, render karo")[0], 0)
        s = status(d)
        self.assertTrue(s["storyboard"]["ok"] and s["preview"]["ok"])
        self.assertEqual(node(APPROVALS, "require", d, "render")[0], 0)

    def test_render_is_refused_without_the_preview(self):
        d = project()
        node(APPROVALS, "approve", d, "storyboard", "--said", "ok")
        code, out = node(APPROVALS, "require", d, "render")
        self.assertEqual(code, 3)
        self.assertIn("preview", out)

    def test_editing_the_script_makes_the_storyboard_stale(self):
        d = project()
        node(APPROVALS, "approve", d, "storyboard", "--said", "ok")
        (d / "script.txt").write_text("One. Two. Three.", encoding="utf-8")
        self.assertFalse(status(d)["storyboard"]["ok"])

    def test_changing_the_scene_plan_makes_the_storyboard_stale(self):
        d = project()
        node(APPROVALS, "approve", d, "storyboard", "--said", "ok")
        v = json.loads((d / "video.json").read_text(encoding="utf-8"))
        v["scenes"][0]["piece"] = "list"
        (d / "video.json").write_text(json.dumps(v), encoding="utf-8")
        self.assertFalse(status(d)["storyboard"]["ok"])

    def test_tweaking_a_scene_param_only_stales_the_preview(self):
        d = project()
        node(APPROVALS, "approve", d, "storyboard", "--said", "ok")
        node(APPROVALS, "approve", d, "preview", "--said", "ok")
        v = json.loads((d / "video.json").read_text(encoding="utf-8"))
        v["scenes"][0]["title"] = "new headline"
        (d / "video.json").write_text(json.dumps(v), encoding="utf-8")
        s = status(d)
        self.assertTrue(s["storyboard"]["ok"])
        self.assertFalse(s["preview"]["ok"])

    def test_make_refuses_to_encode_without_approval(self):
        d = project()
        for flag in ("--draft", None):
            args = [MAKE, d] + ([flag] if flag else [])
            code, out = node(*args)
            self.assertEqual(code, 3, out)
            self.assertIn("approv", out.lower())

    def test_make_lets_the_dry_and_review_checks_run_before_approval(self):
        # the gate must not fire for checks that encode nothing; they may fail later for other reasons
        d = project()
        for flag in ("--dry", "--review", "--prep"):
            self.assertNotEqual(node(MAKE, d, flag)[0], 3)


@unittest.skipUnless(installed(), "engine not installed: python scripts/engine.py setup")
class EnginePyTest(unittest.TestCase):
    def test_render_command_is_gated_too(self):
        d = project()
        r = subprocess.run([sys.executable, str(ENGINE_PY), "render", str(d)], capture_output=True, text=True)
        self.assertEqual(r.returncode, 3, r.stdout + r.stderr)


if __name__ == "__main__":
    unittest.main()
