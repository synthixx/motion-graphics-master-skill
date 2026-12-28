"""greenlight.py and the gate in render.mjs: nothing is built on an idea, a storyboard or stills nobody said yes to (v16, A3)."""
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import greenlight as gl

SECRET = "it made me cry on the bus"
IDEAS = "".join(f"## Idea {n} · {k}\n- Person: Bilal\n- Pressure: the exam\n- Turn: a drop of oil\n- Last picture: 8:40\n- Only here: only a watch\n" for n, k in ((1, "object"), (2, "day"), (3, "machine")))
RENDER = str(ROOT / "film/render.mjs"); READY = bool(shutil.which("ffmpeg") and (ROOT / "film/node_modules/playwright-core").exists())
FILM = "export default { w: 64, h: 64, fps: 10, dur: .4, marks: [0, .2], draw(g, t) { g.fillStyle = '#eee'; g.fillRect(0, 0, 64, 64); g.fillStyle = '#d33'; g.fillRect(t * 50, 20, 20, 20); } };"


class Film(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory(); self.addCleanup(t.cleanup); self.d = Path(t.name) / "O'Brien film"; (self.d / "out").mkdir(parents=True); self.brief("ask")
        self.put("story.md", IDEAS + f"- Chosen: 2 because {SECRET}\n  and that is why\n- Facts: none\n"); self.put("script.txt", "دکان دار رات کو لکھتا ہے۔\n"); self.put("spec.md", "# Film"); self.put("storyboard.png", "png")
        for i in range(3): self.put(f"out/still_{i}.00.jpg", f"jpg{i}")
        self.put("out/film.mp4", "mp4")

    def put(self, name, text): (self.d / name).write_text(text, encoding="utf-8")
    def brief(self, mode): self.put("brief.md", f"- Viewer: Bilal\n- Mode: {mode}\n")
    def yes(self, gate, by="producer", **k): return gl.record(self.d, gate, by, **{"verdict": "pass", "why": "one person", "weakest": "shot 3", "said": "haan" if by == "user" else None, **k})
    def both(self, *gates):
        for g in gates: self.yes(g); self.yes(g, "user")
    def cli(self, *a): return subprocess.run([sys.executable, str(ROOT / "scripts/greenlight.py"), a[0], str(self.d), *a[1:]], capture_output=True, text=True, encoding="utf-8")


class Gates(Film):
    def test_closed_at_first_and_open_after_both(self):
        r = self.cli("check", "--gate", "story"); self.assertEqual(r.returncode, 3, r.stderr); self.assertIn("producer", r.stdout); self.assertIn('greenlight.py" ask', r.stdout)
        self.assertEqual(self.cli("record", "--gate", "story", "--by", "producer", "--verdict", "pass", "--why", "one person", "--weakest", "the turn").returncode, 0)
        r = self.cli("check", "--gate", "story"); self.assertEqual(r.returncode, 3); self.assertIn("--said", r.stdout)
        self.assertEqual(self.cli("record", "--gate", "story", "--by", "user", "--verdict", "pass", "--said", "ہاں ٹھیک ہے").returncode, 0)
        self.assertEqual(self.cli("check", "--gate", "story").returncode, 0); self.assertIn("ہاں", (self.d / "gates.json").read_text(encoding="utf-8"))

    def test_in_auto_the_producers_yes_is_enough(self):
        self.brief("auto"); self.yes("story"); self.assertEqual(gl.check(self.d, "story"), [])
        self.yes("story", "user", verdict="redo", said="no, another one"); self.assertIn("another one", gl.check(self.d, "story")[0]); self.yes("story", "user", said="all right, keep it"); self.assertEqual(gl.check(self.d, "story"), [])          # a no from the user always counts, until they change their mind

    def test_the_film_needs_only_the_producer(self):
        self.both("story", "shots", "stills"); self.yes("film"); self.assertEqual(gl.check(self.d, "film"), []); self.put("out/film.mp4", "another"); self.assertIn("film.mp4", gl.check(self.d, "film")[0])

    def test_refused_records(self):
        for want, k in (("--said", dict(by="user", said=" ")), ("--weakest", dict(weakest="")), ("--why", dict(why=None)), ("--why", dict(why="..."))):
            with self.assertRaisesRegex(ValueError, want): self.yes("story", **k)
        with self.assertRaisesRegex(ValueError, "producer looks first"): self.yes("story", "user")
        with self.assertRaisesRegex(ValueError, "story"): self.yes("shots")
        self.assertFalse((self.d / "gates.json").exists()); self.both("story"); (self.d / "storyboard.png").unlink()
        with self.assertRaisesRegex(ValueError, "storyboard.png"): self.yes("shots")
        r = self.cli("record", "--gate", "story", "--by", "user", "--verdict", "pass"); self.assertEqual(r.returncode, 1); self.assertIn("--said", r.stdout)

    def test_a_change_closes_this_gate_and_the_later_ones_only(self):
        self.both("story", "shots", "stills"); self.yes("film"); self.put("spec.md", "# Film 2")
        self.assertEqual(gl.check(self.d, "story"), [])
        for g in ("shots", "stills", "film"): self.assertIn("spec.md", " ".join(gl.check(self.d, g)), g)
        self.both("shots"); self.assertEqual(gl.check(self.d, "shots"), []); self.assertIn("spec.md", gl.check(self.d, "stills")[0])           # the stills were made from the old spec
        self.both("stills"); self.assertEqual(gl.check(self.d, "stills"), []); self.brief("auto"); self.assertIn("brief.md", gl.check(self.d, "story")[0])

    def test_stills(self):
        self.both("story", "shots"); (self.d / "out/still_2.00.jpg").unlink()
        with self.assertRaisesRegex(ValueError, "three"): self.yes("stills")
        self.put("out/still_2.00.jpg", "jpg"); self.both("stills"); self.put("out/still_9.00.jpg", "a look at another second"); self.assertEqual(gl.check(self.d, "stills"), [])
        self.put("out/still_1.00.jpg", "new"); self.assertIn("still_1.00.jpg", gl.check(self.d, "stills")[0]); (self.d / "out/still_1.00.jpg").unlink(); self.assertIn("still_1.00.jpg", gl.check(self.d, "stills")[0])

    def test_two_redos_then_go_on(self):
        for _ in range(2): self.yes("story", verdict="redo", why="two people in it"); self.assertIn("two people in it", gl.check(self.d, "story")[0])
        with self.assertRaisesRegex(ValueError, "two redos used: go on with the best version and say what is weak"): self.yes("story", verdict="redo")
        self.both("story"); self.assertEqual(gl.check(self.d, "story"), [])
        self.yes("story", "user", verdict="redo", said="ab nahi"); self.assertTrue(gl.check(self.d, "story")); self.yes("story", verdict="redo")          # the user opened it again: a new round

    def test_after_a_redo_from_the_user_both_look_again(self):
        self.yes("story"); self.yes("story", "user", verdict="redo", said="no"); self.put("story.md", IDEAS + "- Chosen: 1 because x\n- Facts: none\n"); self.yes("story"); self.assertIn("user", gl.check(self.d, "story")[0]); self.yes("story", "user"); self.assertEqual(gl.check(self.d, "story"), [])

    def test_an_older_film_has_no_gates(self):
        (self.d / "brief.md").unlink(); r = self.cli("check", "--gate", "film"); self.assertEqual(r.returncode, 0); self.assertIn("older film", r.stdout)

    def test_an_older_film_is_not_asked_or_recorded(self):
        (self.d / "brief.md").unlink()
        for g in ("shots", "film"):
            for a in (("ask",), ("record", "--by", "producer", "--verdict", "pass", "--why", "one person", "--weakest", "x")): r = self.cli(*a, "--gate", g); self.assertEqual((r.returncode, r.stderr), (1, "")); self.assertIn("older film", r.stdout)
        self.assertFalse((self.d / "gates.json").exists())

    def test_a_thumbs_up_is_an_answer(self):
        self.yes("story"); self.yes("story", "user", said="\U0001f44d"); self.assertEqual(gl.check(self.d, "story"), [])
        for s in ("...", "<their words>", "\u2026\u201d"):
            with self.assertRaisesRegex(ValueError, "--said"): self.yes("story", "user", said=s)

    def test_a_gates_file_with_half_an_entry_is_named_too(self):
        self.brief("ask"); self.put("gates.json", '{"story": [{}]}'); r = self.cli("check", "--gate", "story"); self.assertNotIn("Traceback", r.stderr); self.assertIn("cannot be read", r.stdout + r.stderr); self.assertNotEqual(r.returncode, 0)

    def test_a_broken_gates_file_is_named_and_stays_closed(self):
        for t in ("{", "[]"): self.put("gates.json", t); r = self.cli("check", "--gate", "story"); self.assertEqual(r.returncode, 3, r.stderr); self.assertIn("gates.json", r.stdout)


class Ask(Film):
    def test_the_makers_reasons_stay_out(self):
        r = self.cli("ask", "--gate", "story"); self.assertEqual(r.returncode, 0, r.stdout + r.stderr); o = r.stdout
        for w in (SECRET, "that is why", "because"): self.assertNotIn(w, o)
        for w in ("Idea 2 · day", "a drop of oil", "Chosen: 2", str(self.d / "brief.md"), "retell this to a friend", "Cover the name", "what a stranger sees", "--weakest"): self.assertIn(w, o)
        self.assertNotIn(str(self.d / "story.md"), o)                      # the reasons are in it, so its text is printed instead

    def test_a_reason_under_an_idea_stays_out(self):
        for x in (f"I like it: {SECRET}", f"  \n{SECRET}", f"\n{SECRET}", f"- why: {SECRET}", f"- Why: {SECRET}"):
            self.put("story.md", IDEAS.replace("only a watch\n", f"only a watch\n{x}\n", 2) + "- Chosen: 2 because x\n- Facts: none\n"); r = self.cli("ask", "--gate", "story"); self.assertNotIn(SECRET, r.stdout + r.stderr, x)

    def test_exact_files_for_each_gate(self):
        self.assertEqual(self.cli("ask", "--gate", "shots").returncode, 3); self.both("story"); o = self.cli("ask", "--gate", "shots").stdout
        for f in ("script.txt", "spec.md", "storyboard.png"): self.assertIn(str(self.d / f), o)
        self.assertNotIn(SECRET, o); self.both("shots"); o = self.cli("ask", "--gate", "stills").stdout
        for i in range(3): self.assertIn(str(self.d / f"out/still_{i}.00.jpg"), o)
        self.both("stills"); o = self.cli("ask", "--gate", "film").stdout; self.assertIn(str(self.d / "out/film.mp4"), o); self.assertIn("get bored", o)

    def test_missing_evidence_and_an_unfinished_story(self):
        self.put("story.md", f"- Chosen: 2 because {SECRET}\n"); r = self.cli("ask", "--gate", "story"); self.assertEqual(r.returncode, 1); self.assertIn("three ideas", r.stdout); self.assertNotIn(SECRET, r.stdout)
        (self.d / "story.md").unlink(); r = self.cli("ask", "--gate", "story"); self.assertEqual(r.returncode, 1); self.assertIn("story.md", r.stdout)

    def test_it_says_when_the_redos_are_used(self):
        for _ in range(2): self.yes("story", verdict="redo")
        self.assertIn("two redos used", self.cli("ask", "--gate", "story").stdout)

    def test_selfcheck(self): self.assertEqual(subprocess.run([sys.executable, str(ROOT / "scripts/greenlight.py"), "--selfcheck"]).returncode, 0)


@unittest.skipUnless(shutil.which("node"), "node not installed")
class Render(Film):
    def setUp(self): super().setUp(); self.put("film.mjs", FILM)
    def node(self, *a): return subprocess.run(["node", RENDER, str(self.d), *a], capture_output=True, text=True, encoding="utf-8", timeout=110)

    def test_the_full_film_waits_for_the_stills(self):
        for a in ((), ("--scale", "1"), ("--out", str(self.d / "x.mp4"))):
            r = self.node(*a); self.assertEqual(r.returncode, 3, r.stderr); self.assertIn("stills", r.stderr); self.assertIn("--scale 0.5", r.stderr)
        self.assertEqual((self.d / "out/film.mp4").read_text(), "mp4")

    @unittest.skipUnless(READY, "run film/start.py doctor --fix first")
    def test_looks_and_drafts_always_work(self):
        for a, out in ((("--sheet",), "sheet.jpg"), (("--strip", "0-0.2"), "strip.jpg"), (("--still", "0.1"), "still_0.10.jpg"), (("--range", "0-0.2"), "range.mp4"), (("--scale", "0.5"), "draft.mp4")):
            (self.d / "out" / out).unlink(missing_ok=True); r = self.node(*a); self.assertEqual(r.returncode, 0, r.stderr); self.assertTrue((self.d / "out" / out).is_file(), a)
        p = subprocess.Popen(["node", RENDER, str(self.d), "--preview", "--port", "0"], stdout=subprocess.PIPE, text=True)
        try: self.assertIn("live preview", p.stdout.readline())
        finally: p.kill(); p.wait(); p.stdout.close()

    @unittest.skipUnless(READY, "run film/start.py doctor --fix first")
    def test_a_draft_or_a_piece_never_takes_the_place_of_the_film(self):
        self.brief("ask"); (self.d / "out").mkdir(exist_ok=True); (self.d / "out/film.mp4").write_bytes(b"the finished film")
        for a, n in ((("--scale", "0.5"), "draft.mp4"), (("--range", "0-0.2"), "range.mp4")):
            r = self.node(*a); self.assertEqual(r.returncode, 0, r.stderr); self.assertTrue((self.d / "out" / n).is_file(), r.stdout); self.assertEqual((self.d / "out/film.mp4").read_bytes(), b"the finished film")

    @unittest.skipUnless(READY, "run film/start.py doctor --fix first")
    def test_the_full_film_after_the_yes_and_for_an_older_film(self):
        self.both("story", "shots", "stills"); r = self.node(); self.assertEqual(r.returncode, 0, r.stderr); self.assertGreater((self.d / "out/film.mp4").stat().st_size, 500)
        (self.d / "gates.json").unlink(); self.assertEqual(self.node().returncode, 3); (self.d / "brief.md").unlink(); r = self.node(); self.assertEqual(r.returncode, 0, r.stderr)


if __name__ == "__main__":
    unittest.main()
