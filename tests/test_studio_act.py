"""Studio choreography: an agent posts steps (move the cursor, search, drag a library item, drop = real edit) and the server plays them out in time."""
import json
import os
import socket
import subprocess
import sys
import tempfile
import time
import unittest
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from engine import ENGINE, installed  # noqa: E402  the Studio wherever setup put it


@unittest.skipUnless(installed(), "engine not installed: python scripts/engine.py setup")
class StudioActTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        s = socket.socket()
        s.bind(("127.0.0.1", 0))
        cls.port = s.getsockname()[1]
        s.close()
        env = {**os.environ, "SYNTHIXX_PROJECTS": tempfile.mkdtemp(), "PORT": str(cls.port)}
        cls.proc = subprocess.Popen(["node", str(ENGINE / "desktop/local.mjs")], env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        for _ in range(50):
            try:
                cls.call("GET", "/api/projects")
                break
            except Exception:
                time.sleep(0.1)
        cls.call("POST", "/api/new", {"name": "demo"})

    @classmethod
    def tearDownClass(cls):
        cls.proc.terminate()
        cls.proc.wait(5)

    @classmethod
    def call(cls, method, path, body=None):
        req = urllib.request.Request(f"http://127.0.0.1:{cls.port}{path}", method=method, data=json.dumps(body).encode() if body is not None else None)
        try:
            return json.loads(urllib.request.urlopen(req, timeout=5).read() or b"{}")
        except urllib.error.HTTPError as e:
            return {"_status": e.code, **json.loads(e.read() or b"{}")}

    def wait_for(self, fn, timeout=5):
        end = time.time() + timeout
        while time.time() < end:
            v = fn()
            if v:
                return v
            time.sleep(0.05)
        self.fail("timed out")

    def pres(self, by):
        return next((p for p in self.call("GET", "/api/timeline/demo/live")["presence"] if p["by"] == by), None)

    def steps(self, t):
        return [
            {"target": "search", "ms": 60, "search": "click", "note": "looking for a click"},
            {"target": "lib:sfx-click-01", "ms": 60, "note": "picking click-01"},
            {"target": "lane:F1@%s" % t, "ms": 80, "drag": {"id": "sfx-click-01", "label": "click-01"}, "note": "dropping it",
             "ops": [{"op": "add_clip", "track": "F1", "start": t, "dur": 0.1, "kind": "audio", "src": "lib:sfx-click-01"}]},
        ]

    def test_act_plays_steps_and_applies_the_drop(self):
        r = self.call("POST", "/api/timeline/demo/act", {"by": "Sound", "steps": self.steps(2.5)})
        self.assertEqual(r["steps"], 3)
        p = self.wait_for(lambda: (lambda x: x if x and x.get("search") == "click" else None)(self.pres("Sound")))
        self.assertEqual(p["target"], "search")
        self.assertEqual(p["ms"], 60)
        p = self.wait_for(lambda: (lambda x: x if x and x.get("drag") else None)(self.pres("Sound")))
        self.assertEqual(p["drag"]["id"], "sfx-click-01")
        self.assertEqual(p["target"], "lane:F1@2.5")
        self.wait_for(lambda: any(c["track"] == "F1" and c["start"] == 2.5 and c["by"] == "Sound" for c in self.call("GET", "/api/timeline/demo")["state"]["clips"]))
        self.wait_for(lambda: (lambda x: x and not x.get("drag"))(self.pres("Sound")))  # the drag ends after the drop

    def test_two_agents_play_at_the_same_time(self):
        self.call("POST", "/api/timeline/demo/act", {"by": "Sound", "steps": self.steps(4.0)})
        self.call("POST", "/api/timeline/demo/act", {"by": "Sound2", "steps": self.steps(6.0)})
        self.wait_for(lambda: {c["start"] for c in self.call("GET", "/api/timeline/demo")["state"]["clips"] if c["track"] == "F1"} >= {4.0, 6.0})

    def test_bad_steps_are_refused(self):
        for bad in ([], "x", [{"ms": 10}] * 1001, [{"target": "x" * 300}]):
            self.assertEqual(self.call("POST", "/api/timeline/demo/act", {"by": "Sound", "steps": bad}).get("_status"), 400, bad)

    def test_failed_drop_is_reported_and_does_not_stop_the_agent(self):
        self.call("POST", "/api/timeline/demo/act", {"by": "Sound3", "steps": [
            {"target": "lane:F1@1", "ms": 30, "ops": [{"op": "add_clip", "track": "NOPE", "start": 1, "dur": 1}]},
            {"target": "lane:F1@8", "ms": 30, "note": "still going"}]})
        p = self.wait_for(lambda: (lambda x: x if x and x["note"] == "still going" else None)(self.pres("Sound3")))
        self.assertEqual(p["target"], "lane:F1@8")

    def test_a_ghost_step_proposes_instead_of_editing(self):
        op = {"op": "add_clip", "track": "F2", "start": 3, "dur": 2, "kind": "grade", "label": "warm"}
        self.call("POST", "/api/timeline/demo/act", {"by": "Color", "steps": [{"target": "lane:F2@3", "ms": 30, "ghost": {"label": "warm grade", "ops": [op]}}]})
        self.wait_for(lambda: any(g["label"] == "warm grade" and g["by"] == "Color" for g in self.call("GET", "/api/timeline/demo/live")["ghosts"]))
        self.assertFalse(any(c["track"] == "F2" and c["start"] == 3 for c in self.call("GET", "/api/timeline/demo")["state"]["clips"]))

    def add(self, by, track, start, dur=1):
        return self.call("POST", "/api/timeline/demo/ops", {"by": by, "ops": [{"op": "add_clip", "track": track, "start": start, "dur": dur, "kind": "audio", "src": "lib:sfx-click-01"}]})

    def live(self):
        return self.call("GET", "/api/timeline/demo/live")

    def test_claim_keeps_other_agents_out_of_a_lane_region(self):
        self.call("POST", "/api/timeline/demo/claim", {"by": "ClaimA", "track": "F1", "t0": 100, "t1": 110})
        self.assertEqual([c["by"] for c in self.live()["claims"] if c["track"] == "F1" and c["t0"] == 100], ["ClaimA"])
        r = self.add("ClaimB", "F1", 102)
        self.assertEqual(r.get("_status"), 409)
        self.assertIn("claimed by ClaimA", r["error"])
        self.assertNotIn("_status", self.add("ClaimB", "F1", 120))        # outside the region
        self.assertNotIn("_status", self.add("ClaimA", "F1", 103))        # the owner
        self.assertNotIn("_status", self.add("you", "F1", 105))           # the user is never blocked
        self.call("POST", "/api/timeline/demo/claim", {"by": "ClaimA", "release": True})
        self.assertNotIn("_status", self.add("ClaimB", "F1", 104))

    def test_paused_agent_cannot_edit_until_resumed(self):
        self.call("POST", "/api/timeline/demo/pause", {"by": "Rogue", "paused": True})
        self.assertIn("Rogue", self.live()["paused"])
        r = self.add("Rogue", "F1", 130)
        self.assertEqual(r.get("_status"), 409)
        self.assertIn("paused", r["error"])
        self.call("POST", "/api/timeline/demo/pause", {"by": "Rogue", "paused": False})
        self.assertNotIn("_status", self.add("Rogue", "F1", 130))

    def test_revert_removes_only_that_agents_clips(self):
        self.add("Rev1", "F1", 140)
        self.add("Rev2", "F1", 142)
        r = self.call("POST", "/api/timeline/demo/revert", {"by": "Rev1"})
        self.assertEqual(r["removed"], 1)
        who = [c["by"] for c in self.call("GET", "/api/timeline/demo")["state"]["clips"]]
        self.assertNotIn("Rev1", who)
        self.assertIn("Rev2", who)

    def test_say_and_plan_are_visible_to_everyone(self):
        self.call("POST", "/api/timeline/demo/presence", {"by": "Talker", "t": 1, "role": "Sound", "task": "place sfx", "progress": 0.25})
        self.call("POST", "/api/timeline/demo/say", {"by": "Talker", "to": "Critic", "text": "sound pass is ready"})
        self.call("POST", "/api/timeline/demo/plan", {"by": "Talker", "steps": [{"text": "search clicks", "done": True}, {"text": "drop on beats"}]})
        self.call("POST", "/api/timeline/demo/presence", {"by": "Talker", "t": 2})       # later update keeps role, task, progress
        L = self.live()
        me = next(p for p in L["presence"] if p["by"] == "Talker")
        self.assertEqual((me["role"], me["task"], me["progress"]), ("Sound", "place sfx", 0.25))
        self.assertEqual(me["say"]["text"], "sound pass is ready")
        self.assertEqual(L["says"][-1]["to"], "Critic")
        self.assertEqual([x["done"] for x in L["plans"]["Talker"]], [True, False])
        self.call("POST", "/api/timeline/demo/plan", {"by": "Talker", "done": 1})
        self.assertEqual([x["done"] for x in self.live()["plans"]["Talker"]], [True, True])


if __name__ == "__main__":
    unittest.main()
