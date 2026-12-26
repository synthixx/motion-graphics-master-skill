"""The engine MCP server lets any agent (Claude Code, Cursor...) edit live in the Studio and cannot approve or render by itself."""
import json
import os
import socket
import subprocess
import sys
import tempfile
import time
import unittest
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from engine import ENGINE, installed  # noqa: E402  the Studio wherever setup put it


def free_port():
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    p = s.getsockname()[1]
    s.close()
    return p


@unittest.skipUnless(installed(), "engine not installed: python scripts/engine.py setup")
class McpTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.projects = tempfile.mkdtemp()
        cls.port = free_port()
        cls.env = {**os.environ, "SYNTHIXX_PROJECTS": cls.projects, "PORT": str(cls.port), "SYNTHIXX_STUDIO_URL": f"http://127.0.0.1:{cls.port}"}
        cls.studio = subprocess.Popen(["node", str(ENGINE / "desktop/local.mjs")], env=cls.env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        for _ in range(50):
            try:
                cls.http("GET", "/api/projects")
                break
            except Exception:
                time.sleep(0.1)
        cls.http("POST", "/api/new", {"name": "m"})
        cls.mcp = subprocess.Popen(["node", str(ENGINE / "mcp/server.mjs")], env=cls.env, stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)
        cls.n = 0

    @classmethod
    def tearDownClass(cls):
        cls.mcp.terminate()
        cls.studio.terminate()

    @classmethod
    def http(cls, method, path, body=None):
        req = urllib.request.Request(f"http://127.0.0.1:{cls.port}{path}", method=method, data=json.dumps(body).encode() if body is not None else None)
        return json.loads(urllib.request.urlopen(req, timeout=10).read() or b"{}")

    @classmethod
    def rpc(cls, method, params=None):
        cls.n += 1
        cls.mcp.stdin.write(json.dumps({"jsonrpc": "2.0", "id": cls.n, "method": method, "params": params or {}}) + "\n")
        cls.mcp.stdin.flush()
        return json.loads(cls.mcp.stdout.readline())["result"]

    def call(self, tool, **args):
        r = self.rpc("tools/call", {"name": tool, "arguments": args})
        return r["isError"], r["content"][0]["text"]

    def test_live_editing_tools_are_listed_but_not_approve(self):
        names = {t["name"] for t in self.rpc("tools/list")["tools"]}
        for n in ("timeline_get", "timeline_ops", "presence", "act", "claim", "say", "plan", "propose_edit", "library_search", "gates", "approvals_status", "write_storyboard"):
            self.assertIn(n, names)
        self.assertFalse([n for n in names if "approve" in n and n != "approvals_status"])

    def test_agent_cursor_and_real_edit_show_up_in_the_studio(self):
        self.assertFalse(self.call("presence", project="m", by="Claude", t=2.5, track="F2", note="looking at the grade")[0])
        live = self.http("GET", "/api/timeline/m/live")
        self.assertEqual([(p["by"], p["t"]) for p in live["presence"] if p["by"] == "Claude"], [("Claude", 2.5)])
        err, out = self.call("timeline_ops", project="m", by="Claude", ops=[{"op": "add_clip", "track": "F2", "start": 0, "dur": 2, "kind": "grade", "label": "warm", "params": {"lut": "warm"}}])
        self.assertFalse(err, out)
        self.assertEqual([c["by"] for c in self.http("GET", "/api/timeline/m")["state"]["clips"] if c["by"] == "Claude"], ["Claude"])

    def test_act_moves_the_cursor_and_drops_a_real_edit(self):
        steps = [{"target": "search", "ms": 40, "search": "click"}, {"target": "lane:F1@3", "ms": 60, "drag": {"id": "sfx-click-01", "label": "click-01"},
                 "ops": [{"op": "add_clip", "track": "F1", "start": 3, "dur": 0.1, "kind": "audio", "src": "lib:sfx-click-01"}]}]
        err, out = self.call("act", project="m", by="Claude2", steps=steps)
        self.assertFalse(err, out)
        for _ in range(40):
            if any(c["by"] == "Claude2" for c in self.http("GET", "/api/timeline/m")["state"]["clips"]):
                break
            time.sleep(0.05)
        else:
            self.fail("the drop never happened")

    def test_claim_say_and_plan_reach_the_studio(self):
        self.assertFalse(self.call("claim", project="m", by="Claude3", track="A2", t0=0, t1=5)[0])
        self.assertFalse(self.call("say", project="m", by="Claude3", to="Critic", text="music lane is mine for 5 s")[0])
        self.assertFalse(self.call("plan", project="m", by="Claude3", steps=["pick a track", "drop it"])[0])
        L = self.http("GET", "/api/timeline/m/live")
        self.assertIn("Claude3", [c["by"] for c in L["claims"]])
        self.assertEqual(L["says"][-1]["text"], "music lane is mine for 5 s")
        self.assertEqual([x["text"] for x in L["plans"]["Claude3"]], ["pick a track", "drop it"])

    def test_proposed_edit_waits_for_the_user(self):
        self.call("propose_edit", project="m", by="Claude", label="cool grade", ops=[{"op": "add_clip", "track": "F2", "start": 5, "dur": 1, "kind": "grade", "label": "cool", "params": {}}])
        self.assertEqual([g["label"] for g in self.http("GET", "/api/timeline/m/live")["ghosts"]], ["cool grade"])
        self.assertNotIn("cool", [c["label"] for c in self.http("GET", "/api/timeline/m")["state"]["clips"]])

    def test_render_is_refused_until_the_user_approved(self):
        err, out = self.call("render", name="m")
        self.assertTrue(err)
        self.assertIn("NOT APPROVED", out)


if __name__ == "__main__":
    unittest.main()
