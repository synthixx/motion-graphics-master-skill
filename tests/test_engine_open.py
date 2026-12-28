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
    def test_every_engine_file_comes_along(self):
        # a film with shots.js was black in the Studio: only three files were named by hand
        with tempfile.TemporaryDirectory() as d:
            film, assets = Path(d, "film"), Path(d, "assets")
            film.mkdir(), (film / "film.mjs").write_text("import { play } from '/lib/shots.js';", encoding="utf-8")
            engine.bring_files(film, assets)
            self.assertEqual({p.name for p in (assets / "lib").iterdir()}, {p.name for p in (ROOT / "film").glob("*.js")})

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

    def test_shots_go_around_what_the_user_changed_by_hand(self):
        v = lambda i, a, b: {"id": i, "track": "V1", "start": a, "dur": b - a, "src": "p", "label": i, "params": {"in": a} if a else {}}
        _, on, kept = engine.changes([v("film-1", 0, 1), v("film-2", 1.5, 2.5)], [v("film-0", 0, 1.8), v("film-2", 1.8, 2.2), v("film-3", 2.2, 4)], {"film-2"})
        self.assertEqual([(o["id"], o["start"], o["dur"], o["params"]) for o in on], [("film-0", 0, 1.5, {}), ("film-3", 2.5, 1.5, {"in": 2.5})])
        self.assertEqual(kept, ["film-2"])
        self.assertEqual([(x["id"], x["start"], x["dur"]) for x in engine.beside(v("film-0", 0, 4), [(1, 2)])], [("film-0", 0, 1), ("film-0-2", 2, 2)])

    def test_the_release_names_a_real_studio_commit(self):
        self.assertRegex(engine.ENGINE_COMMIT, "^[0-9a-f]{40}$")
        self.assertNotEqual(set(engine.ENGINE_COMMIT), {"0"}, "push the Studio first, then write its commit here")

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
        f.write_text('{"mcpServers": {"other": {"command": "x"}, "synthixx": {"command": "old", "env": {"SYNTHIXX_PROJECTS": "E:/films"}}}, "keep": 1}')
        self.assertEqual(go().returncode, 0)
        d = json.loads(f.read_text(encoding="utf-8"))
        self.assertEqual((d["keep"], d["mcpServers"]["other"]), (1, {"command": "x"}))
        door = d["mcpServers"]["synthixx"]
        self.assertEqual(door["env"], {"SYNTHIXX_PROJECTS": "E:/films"})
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
        env = {**os.environ, "SYNTHIXX_ENGINE": str(engine.ENGINE), "SYNTHIXX_PROJECTS": str(d / "projects"), "SYNTHIXX_PORT": str(port), "SYNTHIXX_NO_OPEN": "1", "HOME": str(home), "USERPROFILE": str(home), "PYTHONIOENCODING": "cp1252"}  # what a pipe is on Windows
        film = d / "my film"
        (film / "audio").mkdir(parents=True)
        shutil.copy(next((ROOT / "film/karak/audio").glob("*.ogg")), film / "audio/tick.ogg")
        (film / "spec.md").write_text(SPEC, encoding="utf-8")
        (film / "assets").mkdir()
        subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "color=c=0xff0000:s=16x16", "-frames:v", "1", str(film / "assets/card.png")], check=True)
        (film / "film.mjs").write_text("import { image } from '/lib/film.js';\nimport { green } from '/colours.js';\nimport { phone } from '/lib/apps.js';\nlet card;\nexport default { w: 1080, h: 1920, fps: 30, dur: 3, async load() { card = await image('/assets/card.png'); }, draw(g, t) { g.fillStyle = green; g.fillRect(0, 0, 1080, 1920); if (t < 1) g.drawImage(card, 0, 0, 1080, 1920); } };\n", encoding="utf-8")
        (film / "colours.js").write_text("export const green = '#00ff00';\n")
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
            self.assertTrue((d / "projects/my-film/assets/fonts/Geist-VF.ttf").exists(), "the fonts apps.js loads by itself")
            r = run("call", "say", json.dumps({"project": "my-film", "text": "\u0633\u0644\u0627\u0645"}))
            self.assertEqual((r.returncode, r.stderr), (0, ""))
            # the user drags "tick"; the agent then moves both sounds and changes the picture
            urllib.request.urlopen(urllib.request.Request(f"http://127.0.0.1:{port}/api/timeline/my-film/ops", method="POST", headers={"content-type": "application/json", "origin": f"http://127.0.0.1:{port}"},
                                                          data=json.dumps({"by": "you", "ops": [{"op": "move_clip", "id": clips()["tick"]["id"], "start": .3}, {"op": "set_clip", "id": clips()["Two"]["id"], "params": {"opacity": .9}}]}).encode())).read()
            (film / "cues.json").write_text(json.dumps({"dur": 3, "cues": [{**cue, "t": 1.4}, {**cue, "t": 2.4, "why": "tock"}]}))
            (film / "spec.md").write_text(SPEC.replace("### 0.00-1.00 · One\n### 1.00-2.50", "### 0.00-0.50 · Zero\n### 0.50-1.50 · One\n### 1.50-2.50"), encoding="utf-8")
            before = clips()["tock"]["start"]
            r = run("open", str(film))
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            self.assertIn("left as the user has them: Two, tick", r.stdout)
            self.assertEqual(sorted((c["label"], c["start"], c["dur"]) for c in clips().values() if c["track"] == "V1"), [("Not in the spec yet", 2.5, .5), ("One", .5, .5), ("Two", 1, 1.5), ("Zero", 0, .5)])
            self.assertAlmostEqual(clips()["tick"]["start"], .3)
            self.assertAlmostEqual(clips()["tock"]["start"] - before, .4, places=2)
        finally:
            run("stop")
        with socket.socket() as s:
            self.assertNotEqual(s.connect_ex(("127.0.0.1", port)), 0, "stop must close the Studio")


if __name__ == "__main__":
    unittest.main()
