"""Studio live layer: agent cursors (presence), ghost edits with accept/reject, and quality-gate segments."""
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


def free_port():
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    port = s.getsockname()[1]
    s.close()
    return port


@unittest.skipUnless(installed(), "engine not installed: python scripts/engine.py setup")
class StudioLiveTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.projects = tempfile.mkdtemp()
        cls.port = free_port()
        env = {**os.environ, "SYNTHIXX_PROJECTS": cls.projects, "PORT": str(cls.port)}
        cls.proc = subprocess.Popen(["node", str(ENGINE / "desktop/local.mjs")], env=env,
                                    stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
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
    def call(cls, method, path, body=None, user=False):  # user = a click in the Studio page; agents have no Origin
        req = urllib.request.Request(f"http://127.0.0.1:{cls.port}{path}", method=method, headers={"origin": f"http://127.0.0.1:{cls.port}"} if user else {},
                                     data=json.dumps(body).encode() if body is not None else None)
        try:
            return json.loads(urllib.request.urlopen(req, timeout=5).read() or b"{}")
        except urllib.error.HTTPError as e:
            return {"_status": e.code, **json.loads(e.read() or b"{}")}

    def live(self):
        return self.call("GET", "/api/timeline/demo/live")

    def test_presence_shows_each_agents_cursor(self):
        self.call("POST", "/api/timeline/demo/presence", {"by": "Motion", "t": 3.5, "track": "F1", "note": "placing a tick"})
        self.call("POST", "/api/timeline/demo/presence", {"by": "Sound", "t": 1.0, "track": "A2"})
        names = {p["by"]: p for p in self.live()["presence"]}
        self.assertEqual(names["Motion"]["t"], 3.5)
        self.assertEqual(names["Motion"]["note"], "placing a tick")
        self.assertIn("Sound", names)

    def test_ghost_edit_changes_nothing_until_accepted(self):
        before = self.call("GET", "/api/timeline/demo")["state"]["clips"]
        op = {"op": "add_clip", "track": "F2", "start": 9, "dur": 1, "kind": "grade", "label": "ghost", "params": {}}
        g = self.call("POST", "/api/timeline/demo/ghost", {"by": "Director", "label": "tighten intro", "ops": [op]})
        self.assertIn(g["id"], [x["id"] for x in self.live()["ghosts"]])
        self.assertEqual(self.call("GET", "/api/timeline/demo")["state"]["clips"], before)

    def test_accept_applies_the_ops_under_the_agents_name(self):
        good = {"op": "add_clip", "track": "F2", "start": 0, "dur": 2, "kind": "grade", "label": "warm", "params": {"lut": "warm"}}
        g = self.call("POST", "/api/timeline/demo/ghost", {"by": "Color", "label": "warm grade", "ops": [good]})
        r = self.call("POST", f"/api/timeline/demo/ghost/{g['id']}/accept", {})
        self.assertEqual(r["_status"], 403, "an agent must not accept its own proposal")
        r = self.call("POST", f"/api/timeline/demo/ghost/{g['id']}/accept", {}, user=True)
        self.assertTrue(r["results"][0]["ok"], r)
        clips = self.call("GET", "/api/timeline/demo")["state"]["clips"]
        self.assertEqual([c["by"] for c in clips if c["label"] == "warm"], ["Color"])
        self.assertNotIn(g["id"], [x["id"] for x in self.live()["ghosts"]])

    def test_reject_drops_the_ghost_and_edits_nothing(self):
        before = len(self.call("GET", "/api/timeline/demo")["state"]["clips"])
        g = self.call("POST", "/api/timeline/demo/ghost", {"by": "Layout", "label": "x",
                      "ops": [{"op": "add_clip", "track": "F2", "start": 5, "dur": 1, "kind": "grade", "label": "nope", "params": {}}]})
        self.call("POST", f"/api/timeline/demo/ghost/{g['id']}/reject", {}, user=True)
        self.assertNotIn(g["id"], [x["id"] for x in self.live()["ghosts"]])
        self.assertEqual(len(self.call("GET", "/api/timeline/demo")["state"]["clips"]), before)

    def test_gates_are_stored_as_red_green_segments(self):
        self.call("POST", "/api/timeline/demo/gates", {"by": "Critic", "gates": [
            {"name": "sound coverage", "ok": True, "t0": 0, "t1": 4}, {"name": "sound coverage", "ok": False, "t0": 4, "t1": 6, "note": "silent"}]})
        gates = self.live()["gates"]
        self.assertEqual([g["ok"] for g in gates], [True, False])
        self.assertEqual(gates[1]["note"], "silent")

    def test_unknown_project_is_a_404(self):
        self.assertEqual(self.call("GET", "/api/timeline/nope/live")["_status"], 404)


if __name__ == "__main__":
    unittest.main()
