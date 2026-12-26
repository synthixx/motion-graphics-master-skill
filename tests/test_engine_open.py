"""A film folder opens in Synthixx Studio, is brought up to date, and the user's own hand edits stay."""
import json
import os
import shutil
import socket
import subprocess
import sys
import tempfile
import unittest
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import engine  # noqa: E402

SPEC = """# Film: T
- Length: 3 s · 1080x1920 · 30 fps
### 0.00-1.00 · One
### 1.00-2.50 · Two
"""


class Plain(unittest.TestCase):
    def test_shots_cover_the_whole_film(self):
        self.assertEqual(engine.shots(SPEC, 3), [[0, 1, "One"], [1, 2.5, "Two"], [2.5, 3, "Not in the spec yet"]])
        self.assertEqual(engine.shots("", 3), [[0, 3, "The film"]])

    def test_only_our_own_untouched_clips_change(self):
        c = lambda i, **k: {"id": i, "track": "F1", "start": 1, "dur": 1, "src": "a", "label": i, "params": {}, **k}
        have = [c("film-a"), c("film-b"), c("film-c"), c("film-old"), c("theirs")]
        off, on, kept = engine.changes(have, [c("film-a"), c("film-b", start=2), c("film-c", start=2), c("film-gone"), c("film-new")], {"film-c", "film-gone"})
        self.assertEqual([o["id"] for o in off], ["film-b", "film-old"])
        self.assertEqual([o["id"] for o in on], ["film-b", "film-new"])
        self.assertEqual(kept, ["film-c", "film-gone (removed by hand)"])

    def test_an_old_studio_inside_the_skill_is_not_used(self):
        inside = ROOT / "engine"
        if not os.environ.get("SYNTHIXX_ENGINE") and engine.version_of(inside) != engine.ENGINE_REF:
            self.assertNotEqual(engine.ENGINE, inside)

    def test_without_the_studio_it_asks_instead_of_downloading(self):
        r = subprocess.run([sys.executable, str(ROOT / "scripts/engine.py"), "open", "x"], env={**os.environ, "SYNTHIXX_ENGINE": tempfile.mkdtemp()}, capture_output=True, text=True)
        self.assertEqual(r.returncode, 2)
        self.assertIn("Ask the user once", r.stderr)


@unittest.skipUnless(engine.installed(), "Studio not installed: python scripts/engine.py setup")
class Live(unittest.TestCase):
    def test_setup_connects_the_agent_through_mcp(self):
        home = Path(tempfile.mkdtemp())
        env = {**os.environ, "SYNTHIXX_ENGINE": str(engine.ENGINE), "HOME": str(home), "USERPROFILE": str(home), "SYNTHIXX_NO_OPEN": "1", "PYTHONIOENCODING": "utf-8"}
        go = lambda: subprocess.run([sys.executable, str(ROOT / "scripts/engine.py"), "mcp", "cursor"], env=env, capture_output=True, text=True, encoding="utf-8")
        f = home / ".cursor/mcp.json"
        f.parent.mkdir()
        f.write_text('{"mcpServers": {"other": {"command": "x"}}, "keep": 1}')
        self.assertEqual(go().returncode, 0)
        d = json.loads(f.read_text(encoding="utf-8"))
        self.assertEqual((d["keep"], d["mcpServers"]["other"]), (1, {"command": "x"}))
        door = d["mcpServers"]["synthixx"]
        r = subprocess.run([door["command"], *door["args"]], env=env, input='{"jsonrpc":"2.0","id":1,"method":"tools/list"}\n', capture_output=True, text=True, encoding="utf-8", timeout=30)
        self.assertIn("timeline_ops", [t["name"] for t in json.loads(r.stdout.splitlines()[0])["result"]["tools"]])
        f.write_text("{ // mine")
        self.assertEqual(go().returncode, 1)
        self.assertEqual(f.read_text(), "{ // mine")

    def test_open_update_and_keep_hand_edits(self):
        with socket.socket() as s:
            s.bind(("127.0.0.1", 0))
            port = s.getsockname()[1]
        d = Path(tempfile.mkdtemp())
        home = d / "home"
        env = {**os.environ, "SYNTHIXX_ENGINE": str(engine.ENGINE), "SYNTHIXX_PROJECTS": str(d / "projects"), "SYNTHIXX_PORT": str(port), "SYNTHIXX_NO_OPEN": "1", "HOME": str(home), "USERPROFILE": str(home), "PYTHONIOENCODING": "utf-8"}
        film = d / "my film"
        (film / "audio").mkdir(parents=True)
        shutil.copy(next((ROOT / "film/karak/audio").glob("*.ogg")), film / "audio/tick.ogg")
        (film / "spec.md").write_text(SPEC, encoding="utf-8")
        (film / "film.mjs").write_text("import { box } from '/lib/film.js';\nexport default { w: 1080, h: 1920, fps: 30, dur: 3, draw(g, t) { g.fillStyle = t < 1 ? '#ff0000' : '#00ff00'; g.fillRect(0, 0, 1080, 1920); } };\n", encoding="utf-8")
        cue = {"t": 1, "file": "audio/tick.ogg", "why": "tick"}
        (film / "cues.json").write_text(json.dumps({"dur": 3, "cues": [cue, {**cue, "t": 2, "why": "tock"}]}))
        run = lambda *a: subprocess.run([sys.executable, str(ROOT / "scripts/engine.py"), *a], env=env, capture_output=True, text=True, encoding="utf-8", timeout=110)
        clips = lambda: {c["label"]: c for c in json.loads(urllib.request.urlopen(f"http://127.0.0.1:{port}/api/timeline/my-film").read())["state"]["clips"]}
        try:
            r = run("open", str(film))
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            self.assertEqual(set(clips()), {"One", "Two", "Not in the spec yet", "tick", "tock"})
            look = run("call", "look", json.dumps({"project": "my-film", "at": [.5, 2]})).stdout
            self.assertNotIn("ERROR", look)
            self.assertIn("rgb 25", look)
            # the user drags "tick"; the agent then moves both sounds and changes the picture
            urllib.request.urlopen(urllib.request.Request(f"http://127.0.0.1:{port}/api/timeline/my-film/ops", method="POST", headers={"content-type": "application/json", "origin": f"http://127.0.0.1:{port}"},
                                                          data=json.dumps({"by": "you", "ops": [{"op": "move_clip", "id": clips()["tick"]["id"], "start": .3}]}).encode())).read()
            (film / "cues.json").write_text(json.dumps({"dur": 3, "cues": [{**cue, "t": 1.4}, {**cue, "t": 2.4, "why": "tock"}]}))
            before = clips()["tock"]["start"]
            r = run("open", str(film))
            self.assertIn("left as the user has them: tick", r.stdout)
            self.assertAlmostEqual(clips()["tick"]["start"], .3)
            self.assertAlmostEqual(clips()["tock"]["start"] - before, .4, places=2)
        finally:
            run("stop")
        with socket.socket() as s:
            self.assertNotEqual(s.connect_ex(("127.0.0.1", port)), 0, "stop must close the Studio")


if __name__ == "__main__":
    unittest.main()
