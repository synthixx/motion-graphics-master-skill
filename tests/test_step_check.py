"""step_check.py: brief, story and script are complete before the next step starts (v16, A2-A3)."""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import step_check as sc

BRIEF = {
    "Input": "topic", "Given": '"a film about the man who fixes watches"', "Mode": "ask", "Viewer": "a student who wears his grandfather's watch",
    "Problem": "it stopped on the morning of his exam", "After": "he takes it to be repaired", "Format": "1080x1920", "Length": "15 s", "Voice": "none",
    "Language": "English", "Look": "a workbench under one lamp", "Real": "none", "Keep": "none", "Guessed": "Length, Look",
}
KINDS = ("object", "day", "machine")


def brief(**over):
    f = {**BRIEF, **over}
    return "".join(f"- {k}: {v}\n" for k, v in f.items() if v is not None)


def idea(n, kind, **over):
    f = {"Person": "Bilal, 19, on the way to an exam", "Pressure": "the watch stops at 8:40", "Turn": "a drop of oil and the wheel turns",
         "Last picture": "8:40 again, and the hand moves on", "Only here": "only a mechanical watch can be woken by a drop of oil", **over}
    return f"## Idea {n} · {kind}\n" + "".join(f"- {k}: {v}\n" for k, v in f.items() if v is not None)


def story(kinds=KINDS, chosen="2 because the day gives it a clock", facts="none", **over):
    return "\n".join(idea(n, k, **over) for n, k in enumerate(kinds, 1)) + (f"\n- Chosen: {chosen}\n" if chosen else "") + (f"- Facts: {facts}\n" if facts else "")


class Folder(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory(); self.addCleanup(t.cleanup); self.d = Path(t.name)

    def put(self, name, text, **k): (self.d / name).write_text(text, **{"encoding": "utf-8", **k})
    def errors(self, step): return " | ".join(sc.check(self.d, step))


class Brief(Folder):
    def one(self, want, **over):
        self.put("brief.md", brief(**over)); e = sc.check(self.d, "brief"); self.assertEqual(len(e), 1, e); self.assertIn(want, e[0]); return e[0]

    def test_a_complete_brief_passes(self):
        for over in ({}, {"Voice": "am_liam"}, {"Voice": "user", "Language": "Urdu"}, {"Real": "logo from <https://a.com>, price 99 (the user said it)"},
                     {"Input": "footage", "Given": '"cut this clip, it has only music"'}, {"Language": "British English", "Voice": "am_liam"}):
            self.put("brief.md", brief(**over)); self.assertEqual(sc.check(self.d, "brief"), [], over)

    def test_the_file_may_come_from_notepad(self):
        self.put("brief.md", brief(), encoding="utf-8-sig"); self.assertEqual(sc.check(self.d, "brief"), [])
        self.put("brief.md", brief(), encoding="utf-16"); self.assertIn("UTF-8", self.errors("brief"))

    def test_no_file(self): self.assertIn("brief.md", self.errors("brief"))

    def test_a_missing_or_empty_field_is_named_with_its_form(self):
        self.one("- Viewer: <one person>", Viewer=None); self.one("- After:", After="")

    def test_an_unfilled_field_is_an_error(self):
        self.one("Problem", Problem="<what goes wrong for them, one real moment>"); self.one("Given", Given='"<the user\'s own words, unchanged>"')
        self.one("Real", Real="logo, <links>"); self.one("After", After="TBD"); self.one("Mode", Mode="ask | auto")

    def test_the_viewer_is_one_person(self):
        for v in ("everyone", "people", "People who like watches", "all users", "the general public"): self.one("one person", Viewer=v)
        for v in ("a user who lost his password", "the owner of a small shop"): self.put("brief.md", brief(Viewer=v)); self.assertEqual(sc.check(self.d, "brief"), [], v)

    def test_fixed_choices(self):
        self.one("topic, prompt, script", Input="idea"); self.one("1080x1920", Format="9:16"); self.one("15 s", Length="short"); self.one("15 s", Length="0 s"); self.one("am_liam", Voice="af_heart")

    def test_the_english_voice_only_reads_english(self):
        for l in ("Urdu", "Roman Urdu and English", "English and Urdu"): self.one("needs the user's voice or none", Voice="am_liam", Language=l)

    def test_a_script_keeps_its_words_unless_the_user_said_otherwise(self):
        g = '"The watch stopped. He ran."'
        e = self.one("Keep", Input="script", Given=g); self.assertIn("words may change:", e)
        self.put("brief.md", brief(Input="script", Given=g + ' · words may change: "yes, improve it"')); self.assertEqual(sc.check(self.d, "brief"), [])
        self.put("brief.md", brief(Input="script", Given=g, Keep="every word")); self.assertEqual(sc.check(self.d, "brief"), [])
        self.one("Keep", Input="script", Given='"Words may change. Nobody can change words."')       # a sentence of the script is not a permission

    def test_a_no_or_an_empty_form_is_not_a_permission(self):
        g = '"The watch stopped. He ran."'
        for k in ("N/A", "None.", "nothing", "no"): self.one("every word", Input="script", Given=g, Keep=k)
        for a in ('"<what the user said>"', "no", '"No, keep every word"', "none", "", '"nahi"'): self.one("every word", Input="script", Given=f"{g} · words may change: {a}")
        for a in ("haan", '"no problem, improve it"'): self.put("brief.md", brief(Input="script", Given=f"{g} · words may change: {a}")); self.assertEqual(sc.check(self.d, "brief"), [], a)

    def test_given_may_hold_many_lines_and_even_our_own_field_names(self):
        self.put("brief.md", brief(Given='"Make a film.\n\n# My notes\n- Length: 40 s\n- Ali: \u06a9\u06cc\u0627 \u062d\u0627\u0644 \u06c1\u06d2\u061f"')); self.assertEqual(sc.check(self.d, "brief"), [])
        f = sc.read_form(self.d / "brief.md"); self.assertEqual(f["Length"], "15 s"); self.assertIn("- Length: 40 s", f["Given"]); self.assertIn("\u061f", f["Given"])
        self.put("brief.md", brief(Given="Make a film.\n- Ali: hello")); self.assertIn("- Ali: hello", sc.read_form(self.d / "brief.md")["Given"])
        self.one("closing quote", Given='"Make a film')


class Story(Folder):
    def one(self, want, **k):
        self.put("story.md", story(**k)); e = sc.check(self.d, "story"); self.assertTrue(any(want in x for x in e), e); return e

    def test_three_ideas_of_three_kinds_pass(self):
        self.put("story.md", story()); self.assertEqual(sc.check(self.d, "story"), [])
        self.put("story.md", story(chosen="Idea 1, because it is small\n  and true").replace(" · ", " - ")); self.assertEqual(sc.check(self.d, "story"), [])

    def test_no_file(self): self.assertIn("story.md", self.errors("story"))

    def test_kinds(self):
        self.one("two ideas of the kind `day`", kinds=("day", "object", "day")); self.one("object, day, machine, inside, place, words, person", kinds=("day", "object", "rocket")); self.one("three ideas", kinds=("day", "object"))

    def test_every_field_is_there(self):
        e = self.one("Idea 1: `- Only here:` is missing", **{"Only here": None}); self.assertEqual(len(e), 3)
        self.one("Idea 2", Turn="<the change>")

    def test_chosen_names_an_idea_and_a_reason(self):
        for c in ("4 because it is best", "2", "2 because", "2 because <reason>", "the second", None): self.one("Chosen", chosen=c)

    def test_facts_need_two_sources_each(self):
        ok = "\n  - The first watch was made in 1510 | https://a.org/x_(y) | Britannica, 'Watch'\n  - It costs 99 | user"
        self.put("story.md", story(facts=ok)); self.assertEqual(sc.check(self.d, "story"), [])
        self.one("Year: 1510", facts="\n- It costs 99 | user\n- Year: 1510 | https://a.org"); self.one("two sources", facts="\n  - It was 1510 | https://a.org"); self.one("two sources", facts="\n  - It was 1510 | https://a.org | https://a.org"); self.one("Facts", facts=None); self.one("Facts", facts=" ")
        self.assertIn("1510", " ".join(self.one("two sources", facts="\n- It was 1510 | one\n- Year: 2 | a | b")))

    def test_every_fact_is_seen(self):
        self.one("It sold a million", facts="\nIt was 1510 | a.org | b.org\nIt sold a million"); self.one("It sold", facts="It was 1510 | a.org | b.org\nIt sold a million | c.org")       # no bullets
        for x in ("none", "N/A", "tbd"): self.one("two sources", facts=f"\n  - It was 1510 | a.org | {x}")
        self.put("story.md", story(facts="\n  - It was a long\n    fact, 1510 | a.org |\n    b.org")); self.assertEqual(sc.check(self.d, "story"), [])

    def test_facts_may_stand_before_a_heading(self):
        for s in ("- Chosen: 1 because x\n- Facts: none\n\n" + story(chosen=None, facts=None), story() + "\n# Notes\nshort\n"): self.put("story.md", s); self.assertEqual(sc.check(self.d, "story"), [])

    def test_a_loose_line_under_a_field_is_named(self):
        loose = lambda x: story().replace("woken by a drop of oil\n", "woken by a drop of oil\n" + x + "\n", 1)
        for x in ("I like this one best", "- why: it is mine", "> my note"): self.put("story.md", loose(x)); e = sc.check(self.d, "story"); self.assertEqual(len(e), 1, x); self.assertIn("Idea 1: `- Only here:`", e[0]); self.assertIn("one line", e[0])
        for x in ("  and nothing else", "\nfree notes"): self.put("story.md", loose(x)); self.assertEqual(sc.check(self.d, "story"), [], x)


UR = ["\u062f\u06a9\u0627\u0646 \u062f\u0627\u0631 \u0631\u0627\u062a \u06a9\u0648 \u062d\u0633\u0627\u0628 \u0644\u06a9\u06be\u062a\u0627 \u06c1\u06d2\u06d4", "\u06a9\u06cc\u0627 \u0622\u067e \u0628\u06be\u06cc\u061f", "\u0627\u0628 app \u06a9\u06be\u0648\u0644\u06cc\u06ba\u06d4"]


class Script(Folder):
    def look(self, lines, **over): self.put("brief.md", brief(**over)); self.put("script.txt", "\n".join(lines)); return sc.check(self.d, "script")

    def test_our_own_script_must_pass_script_check(self):
        self.assertEqual(self.look(["The watch stopped at eight forty.", "One drop of oil woke it up."], Voice="am_liam"), [])
        e = self.look(["Hello everyone, let's dive into watches."], Voice="am_liam"); self.assertTrue(any("greeting" in x for x in e), e); self.assertTrue(all("script.txt" in x for x in e), e)

    def test_needs_a_brief_and_a_script(self):
        self.assertIn("brief.md", self.errors("script")); self.put("brief.md", brief()); self.assertIn("script.txt", self.errors("script")); self.put("script.txt", " \n"); self.assertIn("empty", self.errors("script"))
        self.assertEqual(self.look([""], Input="footage", Given='"only music"'), [])          # a clip with music only has no words
        self.assertIn("--step brief", " ".join(self.look(["Tick."], Viewer="everyone")))

    def test_words_on_screen_are_short(self):
        self.assertEqual(self.look(["One drop of oil woke it up."]), []); e = self.look(["Tick.", "One small drop of oil woke it up."]); self.assertEqual(len(e), 1); self.assertIn("L2", e[0]); self.assertIn("7 words", e[0])

    def test_the_users_script_only_gets_notes(self):
        t = "Hello everyone, let's dive into watches."; k = dict(Input="script", Keep="every word", Voice="user", Given=f'"{t}"')
        self.assertEqual(self.look([t], **k), [])
        r = self.cli("script"); self.assertEqual(r.returncode, 0, r.stdout); self.assertIn("note", r.stdout); self.assertIn("greeting", r.stdout)

    def test_one_changed_word_fails(self):
        k = dict(Input="script", Keep="every word", Voice="user", Language="Urdu", Given='"' + " ".join(UR) + '"')
        self.assertEqual(self.look(UR, **k), []); self.assertEqual(self.look(["\u200f" + UR[0][:-1], *UR[1:]], **k), [])       # the full stop and direction marks are not words
        self.assertEqual(self.look(UR, **{**k, "Given": '"' + "".join(UR) + '"'}), [])                                          # no space after the Urdu full stop
        for bad, line in (([UR[0].replace("\u0631\u0627\u062a", "\u062f\u0646"), *UR[1:]], "L1"), ([UR[0], UR[2]], "L2"), (UR[:2], "\u0627\u0628"), ([*UR, "\u0634\u06a9\u0631\u06cc\u06c1"], "L4")):
            e = self.look(bad, **k); self.assertEqual(len(e), 1, e); self.assertIn(line, e[0]); self.assertIn("Given", e[0])
        self.assertEqual(self.look(UR[:2], **{**k, "Given": k["Given"] + " · words may change: \"haan\""}), [])

    def test_no_to_changes_keeps_the_words(self):
        k = dict(Input="script", Keep="every word", Voice="user")
        for a in ('"<what the user said>"', '"no"'): self.assertIn("L1", " ".join(self.look(["He walked."], **k, Given=f'"He ran." · words may change: {a}')), a)

    def test_invisible_marks_around_the_quotes(self):
        self.assertEqual(self.look(UR, Input="script", Keep="every word", Voice="user", Language="Urdu", Given="\u200f\"" + "\n".join(UR) + "\"\u200f (from WhatsApp)"), [])

    def test_a_script_that_opens_with_speech_needs_its_own_quotes(self):
        self.assertIn("one pair of quotes around the whole script", " ".join(self.look(["Go, he said, and he left."], Input="script", Keep="every word", Voice="user", Given='"Go," he said, and he left.')))

    def test_numbers_and_signs_are_words(self):
        k = dict(Input="script", Keep="every word", Voice="user", Given='"It\u2019s 2.5% off."'); self.assertEqual(self.look(["It's 2.5% off"], **k), [])
        for bad in ("It's 25% off", "It's 2.5 off", "It's -2.5% off"): self.assertEqual(len(self.look([bad], **k)), 1, bad)

    def cli(self, step): return subprocess.run([sys.executable, str(ROOT / "scripts/step_check.py"), str(self.d), "--step", step], capture_output=True, text=True, encoding="utf-8")

    def test_cli(self):
        r = self.cli("brief"); self.assertEqual(r.returncode, 1); self.assertIn("FAIL", r.stdout)
        self.look(UR, Input="script", Keep="every word", Voice="user", Given='"' + UR[0] + '"'); r = self.cli("script"); self.assertEqual(r.returncode, 1, r.stderr); self.assertIn("\u06a9\u06cc\u0627", r.stdout)
        self.look(["Tick."]); r = self.cli("script"); self.assertEqual((r.returncode, r.stdout.splitlines()[-1][:4]), (0, "PASS"))
        self.assertEqual(subprocess.run([sys.executable, str(ROOT / "scripts/step_check.py"), "--selfcheck"]).returncode, 0)


class OneWay(unittest.TestCase):
    def test_nobody_is_sent_to_another_chat_model(self):
        self.assertFalse((ROOT / "references/script-prompt.md").exists())
        for p in [ROOT / "SKILL.md", ROOT / "README.md", *(ROOT / "references").rglob("*.md")]: self.assertNotIn("script-prompt", p.read_text(encoding="utf-8"), p)


if __name__ == "__main__":
    unittest.main()
