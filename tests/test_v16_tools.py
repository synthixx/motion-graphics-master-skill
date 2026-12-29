"""v16: the storyboard drawn by the film, the design check, one sentence made again, the user's own page, the small budget."""
import http.server, importlib.util, json, shutil, subprocess, sys, tempfile, threading, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BROWSER = shutil.which("node") and shutil.which("ffmpeg") and (ROOT / "film/node_modules/playwright-core").exists()
def load(p): s = importlib.util.spec_from_file_location(p.stem, p); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
def run(*a): return subprocess.run([str(x) for x in a], capture_output=True, text=True, encoding="utf-8")
board = load(ROOT / "film/board.py")
SPEC = """# Film: Dot
### 0.00-1.50 · Left
- Says: none
- Cards: S1
- Means: it waits
- Camera: still
### 1.50-3.00 · Right
- Says: none
- Cards: S2, S3
- Means: it is there
- Camera: push 1.00 -> 1.10
- 1.50 b2 it lands · `drop` 0.2 s · by: the word · sound: click
"""
FILM = "export default { w: 64, h: 64, fps: 30, dur: 4.5, grain: 0, marks: [.2, 1, 1.8, 2.6], draw(g, t) { g.fillStyle = '#fff'; g.fillRect(0, 0, 64, 64); g.fillStyle = t >= 1.5 && t < 3 ? '%s' : '#111'; g.fillRect(8, 8, 40, 40); } };\n"


class Tools(unittest.TestCase):
    def setUp(self): t = tempfile.TemporaryDirectory(); self.addCleanup(t.cleanup); self.d = Path(t.name) / "a film"; self.d.mkdir()
    def put(self, n, s): (self.d / n).write_text(s, encoding="utf-8")

    def test_the_design_check_judges(self):
        r = run(sys.executable, ROOT / "scripts/design_check.py", "--selfcheck"); self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_the_example_keeps_its_own_design_file(self):
        d = json.loads((ROOT / "film/studio-v16/design.json").read_text(encoding="utf-8")); self.assertEqual([k for k in load(ROOT / "scripts/design_check.py").NEED if k not in d], [])

    def test_the_board_reads_the_shots(self):
        a, b = board.shots(SPEC); self.assertEqual((a["name"], a["a"], a["b"], b["Cards"], b["sounds"]), ("Left", 0, 1.5, "S2, S3", ["click"]))
        with self.assertRaises(ValueError): board.shots("# no shots")

    def test_a_wish_goes_on_its_card_once(self):
        self.put("spec.md", SPEC); self.put("visuals.md", '## S1 · "a"\n- See: a dot\n\n## S3 · "b"\n- See: a line\n'); redo = lambda *a: run(sys.executable, ROOT / "film/start.py", "redo", self.d, *a)
        r = redo("s3", "make it red"); self.assertEqual(r.returncode, 0, r.stderr); self.assertIn("1.5-3 s", r.stdout); redo("S3", "make it green")
        t = (self.d / "visuals.md").read_text(encoding="utf-8"); self.assertEqual(t.count("- Change:"), 1); self.assertIn("make it green", t.split("## S3")[1]); r = redo("S9", "x"); self.assertEqual(r.returncode, 1); self.assertIn("S1, S3", r.stdout)

    @unittest.skipUnless(BROWSER, "run film/start.py doctor --fix first")
    def test_only_the_seconds_of_one_sentence_are_rendered_again(self):
        film = lambda *a: run("node", ROOT / "film/render.mjs", self.d, "--workers", "1", *a); self.put("film.mjs", FILM % "#c00"); r = film("--redo", "1.5-2.9"); self.assertNotEqual(r.returncode, 0); self.assertIn("no earlier full render", r.stderr)
        r = film(); self.assertEqual(r.returncode, 0, r.stderr); old = next((self.d / "out").glob("parts_*")); self.put("film.mjs", FILM % "#0a0"); r = film("--redo", "1.5-2.9"); self.assertEqual(r.returncode, 0, r.stderr); self.assertIn("2 of 3 parts stay", r.stdout)
        new = next(p for p in (self.d / "out").glob("parts_*") if p != old); same = [(old / f.name).read_bytes() == f.read_bytes() for f in sorted(new.glob("0*.mp4"))]; self.assertEqual(same, [True, False, True])
        n = run("ffprobe", "-v", "error", "-count_frames", "-show_entries", "stream=nb_read_frames", "-of", "csv=p=0", self.d / "out/film.mp4").stdout.strip(" ,\n"); self.assertEqual(n, "135")

    @unittest.skipUnless(BROWSER, "run film/start.py doctor --fix first")
    def test_the_board_the_arrangements_and_the_animatic_are_drawn(self):
        self.put("spec.md", SPEC); self.put("film.mjs", FILM % "#c00")
        for flag, out in (((), "storyboard.png"), (("--shot", "S2"), "out/board_S2.png"), (("--animatic",), "out/animatic.mp4")):
            r = run(sys.executable, ROOT / "film/board.py", self.d, *flag); self.assertEqual(r.returncode, 0, r.stdout + r.stderr); self.assertGreater((self.d / out).stat().st_size, 1000, out)

    @unittest.skipUnless(BROWSER, "run film/start.py doctor --fix first")
    def test_the_users_page_is_measured_and_gaps_are_asked(self):
        (self.d / "site").mkdir(); self.put("site/index.html", "<!doctype html><title>Kiln</title><style>body{margin:0;background:#F6F1EA;color:#22301F;font:18px Georgia}h1,p,a{margin:60px;display:block}a{background:#C4512D;color:#fff;width:200px}</style><h1>Pots that hold tea</h1><p>Thrown by hand in a small room.</p><a href=#>See the pots</a>")
        H = type("H", (http.server.SimpleHTTPRequestHandler,), {"log_message": lambda *a: None}); s = http.server.ThreadingHTTPServer(("127.0.0.1", 0), lambda *a: H(*a, directory=str(self.d / "site"))); threading.Thread(target=s.serve_forever, daemon=True).start(); self.addCleanup(s.server_close); self.addCleanup(s.shutdown)
        r = run(sys.executable, ROOT / "film/start.py", "brand", self.d / "f", f"http://127.0.0.1:{s.server_port}"); self.assertEqual(r.returncode, 0, r.stdout + r.stderr); b = json.loads((self.d / "f/brand.json").read_text(encoding="utf-8"))
        self.assertEqual((b["colour"], b["face"], b["ask"]), ({"ground": "#F6F1EA", "ink": "#22301F", "accent": "#C4512D"}, "Georgia", ["mark"])); self.assertIn("never guess", r.stdout)


if __name__ == "__main__":
    unittest.main()
