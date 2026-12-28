"""memory.py: failure + brand memory, guards, proposals (V11 M5)."""
import json, shutil, subprocess, sys, tempfile, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import memory  # noqa: E402

FIX = ROOT / "tests/fixtures/memory-repeat"
GRADIENT_TEXT = r"(?i)WebkitBackgroundClip\s*:\s*['\"]text"


class Memory(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.t = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def project(self, name="p", plan="", film=""):
        p = self.t / name
        (p / "src").mkdir(parents=True)
        (p / "plan.md").write_text(plan, encoding="utf-8")
        (p / "src/Film.tsx").write_text(film, encoding="utf-8")
        return p

    def test_no_memory_passes(self):
        p = self.project()
        self.assertIsNone(memory.find(p))
        self.assertEqual(memory.check(p, memory.load(None)), [])
        r = subprocess.run([sys.executable, str(ROOT / "scripts/memory.py"), "check", "-p", str(p)], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_find_walks_up(self):
        p = self.project()
        (self.t / "taste").mkdir()
        (self.t / "taste/memory.json").write_text("{}", encoding="utf-8")
        self.assertEqual(memory.find(p), self.t / "taste/memory.json")

    def test_log_dedupes_and_verifies(self):
        m = memory.load(None)
        memory.log_failure(m, "film A", "gradient text", "code", GRADIENT_TEXT, "solid ink type", "2026-12-01")
        memory.log_failure(m, "film B", "gradient text again", "code", GRADIENT_TEXT, "solid ink type", "2026-12-09")
        self.assertEqual(len(m["failures"]), 1)
        f = m["failures"][0]
        self.assertEqual((f["seen"], f["kind"], f["date"]), (2, "verified", "2026-12-01"))
        self.assertEqual(f["films"], ["film A", "film B"])

    def test_bad_regex_rejected(self):
        m = memory.load(None)
        with self.assertRaises(ValueError):
            memory.log_failure(m, "f", "x", "code", "(unclosed", "y", "2026-12-01")
        with self.assertRaises(ValueError):
            memory.log_failure(m, "f", "x", "script", "a", "y", "2026-12-01")
        self.assertEqual(m["failures"], [])

    def test_plan_guard_hits_line(self):
        p = self.project(plan="# Plan\n\n### S1 · \"x\"\n- Device: stat wall of 6 numbers\n")
        m = memory.load(None)
        memory.log_failure(m, "f", "stat wall", "plan", r"(?i)stat wall", "one number, sourced", "2026-12-01")
        hits = memory.check(p, m)
        self.assertEqual(len(hits), 1)
        self.assertIn("plan.md:4", hits[0])
        self.assertIn("one number, sourced", hits[0])

    def test_code_guard_skips_kit_files(self):
        p = self.project(film="export const F = 1;\n")
        (p / "src/mg.tsx").write_text("WebkitBackgroundClip: 'text'\n", encoding="utf-8")  # a kit copy, same name as assets/kit/mg.tsx
        (p / "src/moves").mkdir()
        (p / "src/moves/index.ts").write_text("WebkitBackgroundClip: 'text'\n", encoding="utf-8")
        m = memory.load(None)
        memory.log_failure(m, "f", "gradient text", "code", GRADIENT_TEXT, "solid ink", "2026-12-01")
        self.assertEqual(memory.check(p, m), [])
        (p / "src/Hero.tsx").write_text("const s = { WebkitBackgroundClip: 'text' };\n", encoding="utf-8")
        self.assertIn("src/Hero.tsx:1", memory.check(p, m)[0])

    def canvas(self, **files):
        p = self.t / "canvas"
        p.mkdir()
        for name, text in files.items():
            (p / name.replace("_", ".")).write_text(text, encoding="utf-8")
        return p

    def test_canvas_film_is_read(self):
        p = self.canvas(film_mjs="const INK = '#111';\nconst HOT = '#FF00FF';\n", cues_json='{"cues": [\n{"file": "audio/boom.wav"}]}',
                        spec_md="# Film\n- World: neon grid; b; c; d; e; f\n", brief_md="- Look: neon street\n", script_txt="Go.\nBuy the neon.\n")
        m = memory.load(None)
        for where, pattern in (("plan", "neon"), ("code", "#FF00FF"), ("code", r"boom\.wav")):
            memory.log_failure(m, "f", pattern, where, pattern, "no", "2026-12-01")
        places = {h.split(" at ")[1].split(" → ")[0] for h in memory.check(p, m)}
        self.assertEqual(places, {"spec.md:2", "brief.md:1", "script.txt:2", "film.mjs:2", "cues.json:2"})
        (p / "film.mjs").unlink()  # an older folder: only plan.md and src/ count, as before
        self.assertEqual(memory.check(p, m), [])

    def test_canvas_film_may_say_what_it_never_does(self):
        p = self.canvas(film_mjs="", spec_md="# Film\n- Never: a fade,\n  neon\n- Look: neon ink\n")
        m = memory.load(None)
        memory.log_failure(m, "f", "neon", "plan", "neon", "ink", "2026-12-01")
        hits = memory.check(p, m)
        self.assertEqual(len(hits), 1, hits)
        self.assertIn("spec.md:4", hits[0])

    def test_canvas_script_in_utf16(self):
        p = self.canvas(film_mjs="")
        (p / "script.txt").write_text("neon", encoding="utf-16")
        m = memory.load(None)
        memory.log_failure(m, "f", "neon", "plan", "neon", "ink", "2026-12-01")
        self.assertIn("script.txt:1", "".join(memory.check(p, m)))

    def test_brand_never_guard(self):
        p = self.project(film="<Logo style={{ transform: `rotate(${f}deg)` }} />\n")
        m = memory.load(None)
        memory.set_brand(m, "acme", colors=["#e4002b"], fonts=["Inter"], logo="public/brand/acme.svg",
                         never=[("code", r"<Logo[^>]*rotate", "the mark never spins")])
        self.assertEqual(memory.check(p, m), [])  # brand guards only with --brand
        hits = memory.check(p, m, brand="acme")
        self.assertTrue(hits and "the mark never spins" in hits[0], hits)
        with self.assertRaises(KeyError):
            memory.check(p, m, brand="nope")

    def test_repeat_fixture_prevented(self):
        """film1 shipped with gradient text, the owner rejected it, the failure was logged; film2 (repeat brief) is stopped."""
        film1, film2 = self.t / "film1", self.t / "film2"
        shutil.copytree(FIX / "film1", film1); shutil.copytree(FIX / "film2", film2)
        mem_path = self.t / "taste/memory.json"
        self.assertEqual(memory.check(film1, memory.load(memory.find(film1))), [])  # nothing remembered yet
        cli = [sys.executable, str(ROOT / "scripts/memory.py")]
        subprocess.run(cli + ["log", "-p", str(film1), "--film", "note app launch v1", "--what", "gradient-filled headline",
                              "--where", "code", "--pattern", GRADIENT_TEXT, "--fix", "solid warm-white ink, accent on one word"],
                       check=True, capture_output=True)
        self.assertFalse(mem_path.exists())  # written next to film1 (its own taste/), not in a parent
        self.assertTrue((film1 / "taste/memory.json").exists())
        shutil.copytree(film1 / "taste", self.t / "taste")  # the studio keeps one memory above its films
        r = subprocess.run(cli + ["check", "-p", str(film2)], capture_output=True, text=True)
        self.assertEqual(r.returncode, 1, r.stdout)
        self.assertIn("gradient-filled headline", r.stdout)
        self.assertIn("src/Film.tsx:6", r.stdout)
        fixed = (film2 / "src/Film.tsx").read_text(encoding="utf-8").replace(
            "backgroundImage: 'linear-gradient(90deg, #7b5cff, #ff5ca8)', WebkitBackgroundClip: \"text\", color: 'transparent'", "color: '#ece8e1'")
        (film2 / "src/Film.tsx").write_text(fixed, encoding="utf-8")
        r = subprocess.run(cli + ["check", "-p", str(film2)], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout)

    def test_unknown_brand_message(self):
        p = self.project()
        r = subprocess.run([sys.executable, str(ROOT / "scripts/memory.py"), "check", "-p", str(p), "--brand", "nope"],
                           capture_output=True, text=True)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("brand 'nope' is not in memory", r.stderr)

    def test_recall_lists_failures(self):
        p = self.project()
        m = memory.load(None)
        memory.log_failure(m, "f", "stat wall", "plan", "stat wall", "one sourced number", "2026-12-01")
        memory.save(p / "taste/memory.json", m)
        r = subprocess.run([sys.executable, str(ROOT / "scripts/memory.py"), "recall", "-p", str(p)], capture_output=True, text=True)
        self.assertIn("stat wall", r.stdout)
        self.assertIn("one sourced number", r.stdout)

    def skill_copy(self):
        s = self.t / "skill"
        (s / "references").mkdir(parents=True)
        (s / "references/taste.md").write_bytes((ROOT / "references/taste.md").read_bytes())
        return s

    def verified(self):
        m = memory.load(None)
        for film in ("a", "b"):
            memory.log_failure(m, film, "gradient-filled headline", "code", GRADIENT_TEXT, "solid ink type", "2026-12-01")
        memory.log_failure(m, "c", "stat wall", "plan", "stat wall", "one sourced number", "2026-12-03")  # observed once
        return m

    def test_propose_only_verified(self):
        m = memory.load(None)
        memory.log_failure(m, "c", "stat wall", "plan", "stat wall", "one sourced number", "2026-12-03")
        self.assertEqual(memory.proposal(m, self.skill_copy()), "")

    def test_propose_applies(self):
        s = self.skill_copy()
        before = (s / "references/taste.md").read_bytes()
        d = memory.proposal(self.verified(), s)
        self.assertIn("+## Learned (owner-approved)", d)
        self.assertIn("gradient-filled headline → solid ink type", d)
        self.assertNotIn("stat wall", d)
        self.assertEqual((s / "references/taste.md").read_bytes(), before)  # never self-applied
        (s / "p.diff").write_bytes(d.encode("utf-8"))
        r = subprocess.run(["git", "apply", "--check", "p.diff"], cwd=s, capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        subprocess.run(["git", "apply", "p.diff"], cwd=s, check=True)
        self.assertEqual(memory.proposal(self.verified(), s), "")  # already learned: nothing new to propose

    def test_propose_cli_writes_diff(self):
        p = self.project()
        memory.save(p / "taste/memory.json", self.verified())
        r = subprocess.run([sys.executable, str(ROOT / "scripts/memory.py"), "propose", "-p", str(p)], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        diffs = list((p / "taste/proposals").glob("*.diff"))
        self.assertEqual(len(diffs), 1)
        self.assertIn("git apply", r.stdout)

    def test_style_is_stored_above_the_film(self):
        cli = [sys.executable, str(ROOT / "scripts/memory.py")]
        run = lambda *x: subprocess.run(cli + list(x), capture_output=True, text=True, encoding="utf-8")
        a, b = self.project("a"), self.project("b")
        (a / "spec.md").write_text("# Film\n- World: cream enamel; brush paint; fat Urdu; along the truck; strokes; tin\n", encoding="utf-8")
        memory.save(a / "taste/memory.json", memory.load(None))  # its own taste/ folder must not swallow the style
        self.assertEqual(run("style", "-p", str(a)).returncode, 0)
        r = run("style", "-p", str(b), "--six", "mustard enamel", "brush paint", "fat Latin", "macro", "springs", "wood")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("note: like a in ground, material, type", r.stdout)
        run("style", "-p", str(a))  # again: replaced, not doubled
        self.assertEqual([s["film"] for s in memory.styles(a)], ["b", "a"])
        self.assertIn("fat Urdu", run("recall", "-p", str(a)).stdout)
        r = run("style", "-p", str(self.project("c")))
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("- World:", r.stderr)

    def test_selfcheck(self):
        r = subprocess.run([sys.executable, str(ROOT / "scripts/memory.py"), "--selfcheck"], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)


if __name__ == "__main__":
    unittest.main()
