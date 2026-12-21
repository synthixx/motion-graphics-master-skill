"""The agent team runs through the real agent loop and Anthropic adapter; only the model endpoint is a local stub."""
import json
import os
import socket
import subprocess
import tempfile
import threading
import time
import unittest
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def sse(*events):
    return "".join(f"event: {e['type']}\ndata: {json.dumps(e)}\n\n" for e in events).encode()


def tool_reply(name, args):
    return sse({"type": "message_start", "message": {"usage": {"input_tokens": 5}}},
               {"type": "content_block_start", "index": 0, "content_block": {"type": "tool_use", "id": "t_" + name, "name": name}},
               {"type": "content_block_delta", "index": 0, "delta": {"type": "input_json_delta", "partial_json": json.dumps(args)}},
               {"type": "content_block_stop", "index": 0},
               {"type": "message_delta", "delta": {"stop_reason": "tool_use"}, "usage": {"output_tokens": 5}},
               {"type": "message_stop"})


class Stub(BaseHTTPRequestHandler):
    seen_roles = []

    def log_message(self, *a):
        pass

    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["content-length"])))
        role = __import__("re").search(r"ROLE: (\w+)", body.get("system", "")).group(1)
        Stub.seen_roles.append(role)
        done = any(isinstance(m["content"], list) and any(b.get("type") == "tool_result" for b in m["content"]) for m in body["messages"])
        finish = {"summary": "ok", "status": "complete"}
        if role == "Sound" and not done:
            out = tool_reply("timeline_ops", {"lane": "Sound", "ops": [{"op": "add_clip", "track": "F1", "start": 1, "dur": 0.5, "kind": "audio", "src": "assets/x.wav", "label": "tick"}]})
        elif role == "Color" and not done:
            out = tool_reply("timeline_ops", {"lane": "Color", "ops": [{"op": "add_clip", "track": "F2", "start": 0, "dur": 2, "kind": "grade", "label": "warm", "params": {"lut": "warm"}}]})
        else:
            out = tool_reply("finish", finish)
        self.send_response(200)
        self.send_header("content-type", "text/event-stream")
        self.end_headers()
        self.wfile.write(out)


def free_port():
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    p = s.getsockname()[1]
    s.close()
    return p


class SwarmTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.stub_port = free_port()
        cls.stub = ThreadingHTTPServer(("127.0.0.1", cls.stub_port), Stub)
        threading.Thread(target=cls.stub.serve_forever, daemon=True).start()
        cls.projects = Path(tempfile.mkdtemp())
        (cls.projects / "_config").mkdir()
        (cls.projects / "_config/models.json").write_text(json.dumps([{
            "id": "claude-sonnet", "baseUrl": f"http://127.0.0.1:{cls.stub_port}", "apiKey": "test-key"}]))
        cls.port = free_port()
        env = {k: v for k, v in os.environ.items() if not k.startswith("ANTHROPIC")}
        env.update(SYNTHIXX_PROJECTS=str(cls.projects), PORT=str(cls.port))
        cls.proc = subprocess.Popen(["node", str(ROOT / "engine/desktop/local.mjs")], env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        for _ in range(50):
            try:
                cls.call("GET", "/api/projects")
                break
            except Exception:
                time.sleep(0.1)
        cls.call("POST", "/api/new", {"name": "team"})
        (cls.projects / "team/assets").mkdir(exist_ok=True)
        (cls.projects / "team/assets/x.wav").write_bytes(b"RIFF....WAVE")

    @classmethod
    def tearDownClass(cls):
        cls.proc.terminate()
        cls.stub.shutdown()

    @classmethod
    def call(cls, method, path, body=None):
        req = urllib.request.Request(f"http://127.0.0.1:{cls.port}{path}", method=method, data=json.dumps(body).encode() if body is not None else None)
        try:
            return json.loads(urllib.request.urlopen(req, timeout=10).read() or b"{}")
        except urllib.error.HTTPError as e:
            return {"_status": e.code, **json.loads(e.read() or b"{}")}

    def run_team(self, goal="add sound and a warm grade"):
        for g in self.call("GET", "/api/timeline/team/live")["ghosts"]:
            self.call("POST", f"/api/timeline/team/ghost/{g['id']}/reject", {})
        r = self.call("POST", "/api/agent/team/swarm", {"goal": goal, "model": "claude-sonnet"})
        self.assertNotIn("error", r, r)
        for _ in range(100):
            v = self.call("GET", "/api/agent/team/swarm")
            if v["agents"] and all(a["status"] in ("done", "needs_user", "failed", "cancelled") for a in v["agents"]):
                return v
            time.sleep(0.2)
        self.fail("team did not finish")

    def test_five_real_roles_run_and_edit(self):
        v = self.run_team()
        self.assertEqual(sorted(a["name"] for a in v["agents"]), ["Color", "Critic", "Director", "Editor", "Sound"])
        self.assertTrue(all(a["status"] == "done" for a in v["agents"]), v["agents"])
        clips = self.call("GET", "/api/timeline/team")["state"]["clips"]
        self.assertEqual([c["by"] for c in clips if c["label"] == "tick"], ["Sound"])

    def test_ghost_roles_only_propose(self):
        self.run_team()
        live = self.call("GET", "/api/timeline/team/live")
        self.assertEqual([g["by"] for g in live["ghosts"]], ["Color"])
        clips = self.call("GET", "/api/timeline/team")["state"]["clips"]
        self.assertFalse([c for c in clips if c["label"] == "warm"])

    def test_without_a_model_it_says_so_instead_of_faking(self):
        r = self.call("POST", "/api/agent/team/swarm", {"goal": "x", "model": "ollama"})
        self.assertIn("error", r)


if __name__ == "__main__":
    unittest.main()
