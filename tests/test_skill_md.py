"""SKILL.md stays one short flow (V11 M3, constitution 12) without losing any tool the skill already had (constitution 9)."""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "SKILL.md"

# everything the pre-M3 SKILL.md (four overlays, 203 lines) pointed to; each must stay reachable
FROZEN = [
    "align.py", "bar_check.py", "beat_map.py", "beats.py", "critic_check.py", "cut_list.py", "est_timing.py", "fill_check.py",
    "film_lint.py", "logo.py", "media.py", "mix_check.py", "motion_check.py", "moves_catalog.py", "new_project.py",
    "pattern_catalog.py", "pipeline_state.py", "plan_check.py", "prep_cut.py", "qa_check.py", "raw_review.py", "ref_study.py",
    "reference_grammar.py", "reference_lab.py", "release_gate.py", "render.py", "rhythm_check.py", "route.py", "script_check.py",
    "sheet.py", "shot_find.py", "smooth_check.py", "splice_line.py", "split_sheet.py", "storyboard_check.py", "studio_check.py",
    "style_match.py", "sync_check.py", "theme_check.py", "visual_compile.py", "voice.py", "voice_check.py",
    "REFERENCE_TO_MOTION.md", "ai-asset-sheets.md", "art-direction.md", "asset-factory.md", "continuity.md",
    "creative-intelligence.md", "creator-raw-motion-edit.md", "critic.md", "director.md", "media.md", "modes.md",
    "motion-choreography.md", "moves.md", "plan-format.md", "premium.md", "production-orchestration.md",
    "reference-lab.md", "script.md", "sound.md", "style-profile.md",
    "taste.md", "visual-compilation.md", "visual-devices.md", "visual-rendering.md", "visual-worlds.md",
    "creative-patterns.json", "studio-project.schema.json", "visual-plan.schema.json", "visual-plan.example.json",
    "visual-plan-player.ts", "visual-plan-renderer.tsx", "motion-spec.ts", "worlds.tsx", "continuity.tsx", "kinetic.tsx",
    "V2_IMPLEMENTATION_STATUS.md", "V4_MASTER_BUILD.md", "V4_USER_TEST_PROTOCOL.md", "V4_AUTONOMOUS_MOTION_DESIGN.md",
    "verdicts.md", "styles/*.json", "legacy/guides/agents/*.md",
    "memory.py", "best_of.py",  # V11 M5
    "format_check.py", "a11y_check.py", "locale_check.py",  # V11 M6
]


def linked_refs(text):
    out = []
    for name in set(re.findall(r"\b([A-Za-z0-9_-]+\.md)\b", text)):
        for d in ("references", "legacy/guides", "legacy/guides/agents"):
            if (ROOT / d / name).is_file():
                out.append(ROOT / d / name)
    return out


class SkillMdTest(unittest.TestCase):
    def setUp(self):
        self.text = SKILL.read_text(encoding="utf-8")

    def test_one_short_flow(self):
        n = self.text.count("\n") + 1
        self.assertLessEqual(n, 140, f"SKILL.md has {n} lines")
        self.assertNotIn("overlay (takes precedence", self.text, "the stacked V2/V3/V4 overlays are merged into one flow")

    def test_small_enough_to_read_every_time(self):
        self.assertLessEqual(len(SKILL.read_bytes().replace(b"\r\n", b"\n")), 9000)

    def test_the_first_command_is_next(self):
        body = self.text.split("\n---\n", 1)[1]
        self.assertTrue(re.findall(r"python S/[\w/.-]+(?: \w+)?", body)[0].endswith("start.py next"), "a small model does the first command it sees")
        for step in ("Brief", "Story", "Script", "Shots", "Stills", "Motion and sound", "Finish"):
            self.assertRegex(body, rf"(?m)^\d\. \*\*{step}\*\*", step)
        for must in ("three times", "Mode: auto", "Never answer for", "through its MCP tools", "preview", "render", "start the full render themselves", "greenlight.py"):
            self.assertIn(must, body)

    def test_the_card_of_a_step_lives_in_one_place(self):
        for only_in_the_cards in ("grid-of-many", "Dinner test", "- Viewer:", "2-5 frames later"):
            self.assertNotIn(only_in_the_cards, self.text)

    def test_no_tool_became_unreachable(self):
        # V15: SKILL.md routes voice-led work to classic-pipeline.md, which names the rest
        classic = (ROOT / "legacy/guides/classic-pipeline.md").read_text(encoding="utf-8")
        self.assertIn("classic-pipeline.md", self.text)
        hop = self.text + "".join(p.read_text(encoding="utf-8") for p in linked_refs(self.text + classic))
        lost = [x for x in FROZEN if x not in hop]
        self.assertEqual(lost, [], "named by the old SKILL.md but no longer reachable from SKILL.md or a reference it names")

    def test_named_scripts_and_references_exist(self):
        for f in set(re.findall(r"film/([a-z_]+\.(?:py|mjs|js))", self.text)):
            self.assertTrue((ROOT / "film" / f).is_file(), f)
        for s in set(re.findall(r"S/scripts/([a-z_]+\.py)", self.text)):
            self.assertTrue((ROOT / "scripts" / s).is_file(), s)
        for r in set(re.findall(r"(?:references|legacy/guides)/[A-Za-z0-9_/-]+\.md", self.text)):
            self.assertTrue((ROOT / r).is_file(), r)

    def test_the_main_road_is_short(self):
        self.assertLessEqual(len(list((ROOT / "references").glob("*.md"))), 13, "one guide too many: merge it, or it belongs in legacy/guides")


if __name__ == "__main__":
    unittest.main()
