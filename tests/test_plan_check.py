"""CI coverage for plan_check: the plan.md contract, V11 handoffs, treatment, attention and genre modes."""
import importlib.util
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "plan_check.py"
spec = importlib.util.spec_from_file_location("plan_check", SCRIPT)
pc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pc)

IDS = {"orbit-collapse", "type-on", "morph-card"}
LINES = ["Ready to ship?", "Type the answer.", "It is done."]
HEAD = """## World
- World: one long app canvas
- Hero: icon — the app icon becomes every surface
- Look: warm paper ground, one sage accent
- Mode: {mode}
- Arc: curious → sure
- Idea: one object becomes the next — rejected: a feature list; a talking avatar
- Hero moment: B3 — the card shrinks into the sent bubble
- System: smooth · shutter · accent = sent
- Theme: signal
- Background: studio
- Captions: none
- Assets: product screenshots
- Treatment: ui + typography

"""


def shot(tag, ln, text, device, picture, inn, weight="2", handoff=None, extra=""):
    h = f"- Handoff: {handoff}\n" if handoff else ""
    return (f'### {tag} · {ln} · "{text}"\n- Weight: {weight}\n{h}- Gets: x\n- Device: {device}\n- Picture: {picture}\n'
            f"- Focal: the icon 60 % width\n- Motion: m\n- Depth: ground / icon / words\n- Words: **ship**\n- In: {inn}\n"
            f"- Out: o\n- SFX: none\n- Tests: mute ✓ · how ✓ · focal ✓ · chained ✓ · depth ✓\n{extra}")


def plan(mode="explainer", b2_handoff="icon → composer", b3_handoff="composer → card", b2_in="morph — the icon stretches",
         b3_attention="- Attention: the typed question → the emphasis word → the send press\n"):
    return (HEAD.format(mode=mode)
            + shot("B1", "L1", "Ready to ship?", "orbit-collapse", "the icon with orbiting chips", "start")
            + shot("B2", "L2", "Type the answer.", "type-on", "the icon becomes the composer; text types", b2_in, handoff=b2_handoff)
            + shot("B3", "L3", "It is done.", "morph-card", "the composer grows into the icon card", "zoom — push in", "3",
                   handoff=b3_handoff, extra=b3_attention))


def errs(p, lines=LINES):
    return " | ".join(pc.check(p, lines, IDS))


class PlanCheckTest(unittest.TestCase):
    def test_selfcheck(self):
        r = subprocess.run([sys.executable, str(SCRIPT), "--selfcheck"], capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_valid_v2_plan_passes(self):
        self.assertEqual(errs(plan()), "")

    def test_handoff_chain_in_order(self):
        self.assertEqual(pc.handoffs(plan()), [("B2", "icon", "composer"), ("B3", "composer", "card")])

    def test_handoff_from_must_be_in_previous_shot(self):
        self.assertIn("Handoff", errs(plan(b3_handoff="bubble → card")))

    def test_handoff_needs_two_sides(self):
        self.assertIn("Handoff", errs(plan(b2_handoff="icon")))

    def test_every_mode_requires_handoff_after_first_shot(self):
        # V13: the next scene is born from the previous one in every mode, not only ui-promo
        self.assertIn("B2: 'Handoff:'", errs(plan(mode="ui-promo", b2_handoff=None)))
        self.assertIn("B2: 'Handoff:'", errs(plan(mode="explainer", b2_handoff=None)))

    def test_captions_line_is_optional(self):
        # V13: captions are off unless the user asked; a plan without the line is fine
        self.assertEqual(errs(plan().replace("- Captions: none\n", "")), "")

    def test_said_brand_as_text_badge_fails(self):
        p = plan().replace("- Assets: product screenshots", "- Assets: OpenAI as a clean text badge (logo.py MISS)")
        self.assertIn("real mark", errs(p, ["Ready to ship with OpenAI?", "Type the answer.", "It is done."]))

    def test_ui_promo_cut_only_when_masked(self):
        self.assertIn("masked", errs(plan(mode="ui-promo", b2_in="cut — to the composer")))
        self.assertEqual(errs(plan(mode="ui-promo", b2_in="cut — masked: crash out of the orbit")), "")

    def test_treatment_required_and_known(self):
        self.assertIn("Treatment", errs(plan().replace("- Treatment: ui + typography\n", "")))
        self.assertIn("Treatment", errs(plan().replace("ui + typography", "ui + vibes")))
        self.assertEqual(errs(plan().replace("ui + typography", "data")), "")

    def test_weight_three_needs_attention_path(self):
        self.assertIn("Attention", errs(plan(b3_attention="")))
        self.assertIn("Attention", errs(plan(b3_attention="- Attention: the question → the send\n")))

    def test_mode_must_be_a_known_mode(self):
        self.assertIn("Mode 'vlog'", errs(plan(mode="vlog")))
        self.assertIn("ui-promo", pc.known_modes())
        self.assertTrue({"explainer", "documentary", "product", "music-led"} <= pc.known_modes())

    def test_new_project_profile_sets_fps_unless_given(self):
        sys.path.insert(0, str(ROOT / "scripts"))
        import new_project
        self.assertEqual(new_project.resolve("ui-promo", None, None), ("1080x1920", 60))
        self.assertEqual(new_project.resolve("ui-promo", "1920x1080", 30), ("1920x1080", 30))
        self.assertEqual(new_project.resolve(None, None, None), ("1080x1920", 60))  # V13: motion graphics default to 60 fps (smooth)
        self.assertEqual(new_project.resolve("documentary", None, None)[1], 30)

    def test_v1_plan_needs_no_v11_lines(self):
        v1 = ('## World\n- World: w\n- Hero: icon — travels\n- Look: l\n\n'
              + "".join(shot(f"S{i}", "", t, d, "the icon", m).replace(" ·  · ", " · ").replace("- Weight: 2\n", "")
                        for i, (t, d, m) in enumerate(zip(LINES, sorted(IDS), ["start", "morph", "zoom"]), 1)))
        self.assertEqual(errs(v1), "")


if __name__ == "__main__":
    unittest.main()


class BestOfN(unittest.TestCase):
    """V11 M5: Variants (best-of-N) only on Weight-3 shots, 2-3 of them, and a Pick that names one."""
    V = "- Variants: a the card shrinks into the bubble; b the bubble swallows the card\n"

    def test_variants_on_weight3_pass(self):
        p = plan().replace("- Attention:", self.V + "- Pick: b — reads in one look\n- Attention:")
        self.assertEqual(errs(p), "")

    def test_variants_on_weight2_fail(self):
        p = plan().replace("- In: morph — the icon stretches", self.V + "- In: morph — the icon stretches")
        self.assertIn("B2: 'Variants:' only on a Weight-3 shot", errs(p))

    def test_variant_count(self):
        four = "- Variants: a one; b two; c three; d four\n"
        self.assertIn("2 or 3 variants", errs(plan().replace("- Attention:", four + "- Attention:")))
        one = "- Variants: a one\n"
        self.assertIn("2 or 3 variants", errs(plan().replace("- Attention:", one + "- Attention:")))

    def test_pick_must_name_a_variant(self):
        p = plan().replace("- Attention:", self.V + "- Pick: c — why not\n- Attention:")
        self.assertIn("Pick 'c' is not one of a, b", errs(p))

    def test_pick_needs_variants(self):
        self.assertIn("'Pick:' without 'Variants:'", errs(plan().replace("- Attention:", "- Pick: a — x\n- Attention:")))


class VisualWriting(unittest.TestCase):
    """V12: the point of the film is chosen from three concepts of different kinds, never stock AI imagery,
    and a line that says something happens shows it happening."""
    C = ("- Concepts: literal: the card is stamped done; demonstration: the cursor presses send by itself; "
         "metaphor: a baton handed over\n- Chosen: demonstration — the act itself, no symbol\n")

    def with_concepts(self, c=None):
        return plan().replace("- Attention:", (self.C if c is None else c) + "- Attention:")

    def test_concepts_of_three_kinds_pass_with_no_warnings(self):
        self.assertEqual(errs(self.with_concepts()), "")
        self.assertEqual(pc.warnings(self.with_concepts(), LINES), [])

    def test_concepts_need_three_different_kinds(self):
        c = "- Concepts: literal: a; literal: b; metaphor: c\n- Chosen: literal — x\n"
        self.assertIn("B3: Concepts", errs(self.with_concepts(c)))

    def test_concept_kind_must_be_known(self):
        c = "- Concepts: literal: a; vibes: b; metaphor: c\n- Chosen: literal — x\n"
        self.assertIn("'vibes'", errs(self.with_concepts(c)))

    def test_chosen_must_name_a_listed_kind(self):
        c = self.C.replace("Chosen: demonstration", "Chosen: data")
        self.assertIn("Chosen 'data'", errs(self.with_concepts(c)))

    def test_missing_concepts_on_weight3_only_warns(self):
        self.assertEqual(errs(plan()), "")
        self.assertTrue(any("B3" in w and "Concepts" in w for w in pc.warnings(plan(), LINES)))

    def test_stock_ai_picture_fails_on_the_point(self):
        p = self.with_concepts().replace("the composer grows into the icon card", "a glowing brain over a circuit board")
        self.assertIn("B3: cliché", errs(p))

    def test_stock_picture_elsewhere_warns(self):
        p = self.with_concepts().replace("the icon with orbiting chips", "a robot head with a hologram")
        self.assertEqual(errs(p), "")
        self.assertTrue(any("B1" in w and "cliché" in w for w in pc.warnings(p, LINES)))

    def test_cliche_allowed_when_the_line_says_it(self):
        lines = ["Ready to ship the robot?", "Type the answer.", "It is done."]
        p = (self.with_concepts().replace('"Ready to ship?"', '"Ready to ship the robot?"')
             .replace("the icon with orbiting chips", "the robot head turns"))
        self.assertEqual(errs(p, lines), "")
        self.assertFalse(any("cliché" in w for w in pc.warnings(p, lines)))

    def test_action_line_must_show_the_action(self):
        p = self.with_concepts().replace("the icon becomes the composer; text types", "a calm gradient with the logo")
        self.assertTrue(any("B2" in w and "happening" in w for w in pc.warnings(p, LINES)))
