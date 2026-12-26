import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import ideas  # noqa: E402


class IdeaEngineTest(unittest.TestCase):
    def test_same_seed_same_film(self):
        self.assertEqual(ideas.deal(6, seed=7), ideas.deal(6, seed=7))

    def test_different_seeds_differ(self):
        self.assertNotEqual(ideas.deal(6, seed=1), ideas.deal(6, seed=2))

    def test_chain_is_continuous(self):
        film = ideas.deal(8, seed=3)
        for prev, shot in zip(film["shots"], film["shots"][1:]):
            self.assertEqual(shot["from"], prev["to"])   # the next scene is made from the previous one
            self.assertNotEqual(shot["from"], shot["to"])

    def test_no_repeat_in_a_row_and_never_one_way(self):
        for seed in range(200):
            shots = ideas.deal(8, seed=seed)["shots"]
            for a, b in zip(shots, shots[1:]):
                self.assertNotEqual(a["transform"], b["transform"])
                self.assertNotEqual(a["camera"], b["camera"])
                self.assertNotEqual(ideas.axis(a["camera"]), ideas.axis(b["camera"]))
            pans = sum(ideas.axis(s["camera"]) == "x" for s in shots)
            self.assertLessEqual(pans / len(shots), 0.35)

    def test_look_is_kept_when_the_user_gives_one(self):
        self.assertEqual(ideas.deal(4, seed=5, look="dark neon")["look"], "dark neon")

    def test_thousands_of_ideas(self):
        self.assertGreater(ideas.count(6), 1_000_000)

    def test_markdown_has_plan_lines(self):
        text = ideas.markdown(ideas.deal(3, seed=9))
        self.assertIn("- Handoff:", text)
        self.assertIn("- Camera:", text)

    def test_worlds_have_six_choices_and_cross(self):
        self.assertEqual(len(ideas.WORLDS), 8)
        self.assertTrue(all(tuple(w) == ideas.memory.SIX and all(w.values()) for w in ideas.WORLDS.values()))
        for seed in range(50):
            (a, first), (b, second) = ideas.deal_worlds(2, seed=seed, material="wool and chalk")
            self.assertNotEqual(a, b.split(" x ")[0])
            base, other = b.split(" x ")
            self.assertEqual(first, {**ideas.WORLDS[a], "material": "wool and chalk"})
            self.assertEqual((second["ground"], second["material"], second["motion"]),
                             (ideas.WORLDS[base]["ground"], "wool and chalk", ideas.WORLDS[other]["motion"]))

    def test_worlds_note_a_repeat_but_never_refuse(self):
        cli = [sys.executable, str(Path(ideas.__file__)), "--worlds", "8", "--seed", "1"]
        with tempfile.TemporaryDirectory() as t:
            (Path(t) / "taste").mkdir()
            (Path(t) / "next").mkdir()
            old = [{"film": f"f{i}", "date": "2026-12-01", **w} for i, w in enumerate(ideas.WORLDS.values())]
            (Path(t) / "taste/memory.json").write_text(json.dumps({"styles": old}), encoding="utf-8")
            run = lambda *x: subprocess.run([*cli, "-p", str(Path(t) / "next"), *x], capture_output=True, text=True, encoding="utf-8")
            r = run()
            self.assertEqual((r.returncode, r.stdout.count("- World: ")), (0, 8))
            self.assertIn("like your film 'f7'", r.stdout)
            self.assertNotIn("'f4'", r.stdout)   # only the last three count
            r = run("--look", "dark neon")
            self.assertIn("dark neon", r.stdout)
            self.assertNotIn("note", r.stdout)


if __name__ == "__main__":
    unittest.main()
