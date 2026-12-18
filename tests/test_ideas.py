import sys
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


if __name__ == "__main__":
    unittest.main()
