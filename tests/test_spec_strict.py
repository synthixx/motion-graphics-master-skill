"""The strict spec (V16): every sentence has its shot, every shot has a meaning, a kind of frame, a choreography and a camera."""
import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import spec_check as S  # noqa: E402

HEAD = """# Film: Night accounts
- Length: 9 s · 1080x1920 · 30 fps
- Story: a shopkeeper gets his evening back
- Thread: lamp (on the desk, in the window, in his hand)
- World: paper; ink; Geist; push; springs; wood
- Pace: about 9 new pictures
- Grid: 80 BPM (beat 0.75 s)
- Look: #F4EFE6 paper, #1B1712 ink, #D9652B lamp
- Never: neon
## Beats
"""
SAYS = ["The shopkeeper writes his accounts by hand every night.", "His children are asleep when he comes home.", "دکان بند ہو چکی ہے۔", "Now the phone app counts, اور وہ گھر جاتا ہے۔"]
SHOTS = [dict(Name="Ledger", Says=SAYS[0], Means="his day ends hours after the shop does", Frame="top-down", Moves="lead the pen writes a line (0.36 s) -> follow a shutter's shadow drops 3 f later -> rest while the lamp dims", Camera="push"),
         dict(Name="Home", Says=SAYS[1], Means="the work costs him his family", Frame="small-in-wide", Moves="lead the door opens -> follow light runs over the floor 3 f later -> rest while the camera glides on", Camera="glide"),
         dict(Name="Shutter", Says=SAYS[2], Means="اب کوئی گاہک نہیں آئے گا", Frame="macro", Moves="lead the shutter drops -> follow dust lifts 2 f later -> rest while the dust sinks", Camera="crash"),
         dict(Name="Phone", Says=SAYS[3], Means="the evening belongs to him again", Frame="in-hand", Moves="lead the thumb presses -> follow the total rolls 4 f later -> rest while the camera pushes on", Camera="punch")]


def film(*changes, head=HEAD, n=4):
    """changes: (shot number from 1, field, new value or None to leave the line out)"""
    shots = [dict(s) for s in SHOTS[:n]]; d = 9 / n; out = head
    for i, k, v in changes: shots[i - 1][k] = v
    for i, s in enumerate(shots):
        a, b = i * d, (i + 1) * d
        out += f"### {a:.2f}-{b:.2f} · {s['Name']}\n" + "".join(f"- {k}: {v}\n" for k, v in s.items() if k != "Name" and v is not None)
        out += "- From: the lamp stays where it was\n- Picture: the lamp 700 px wide at y 900, ledger 980 px\n"
        out += "".join(f"- {a + j * .75:.2f} the lamp moves · `drop` 0.36 s\n" for j in range(round(d / .75)))
    return out


def notes(text): return [x for x in S.check(text, strict=True, script="\n".join(SAYS))[1] if "names a sound" not in x]


def strict(text, script=None): return S.check(text, strict=True, script="\n".join(SAYS) if script is None else script)[0]


def cli(*a):
    r = subprocess.run([sys.executable, str(ROOT / "scripts/spec_check.py"), *map(str, a)], capture_output=True, text=True, encoding="utf-8"); return r.returncode, r.stdout + r.stderr


class StrictSpec(unittest.TestCase):
    def one(self, errors, *words):
        self.assertEqual(len(errors), 1, errors)
        for w in words: self.assertIn(w, errors[0])

    def test_a_good_film_passes(self):
        self.assertEqual(strict(film()), [])

    def test_without_strict_nothing_new_is_asked(self):
        bare = film(*((i, k, None) for i in (1, 2, 3, 4) for k in ("Says", "Means", "Frame", "Moves", "Camera")))
        self.assertEqual(S.check(bare)[0], [])
        self.assertEqual(S.check(film((1, "Frame", "nonsense"), (2, "Camera", "drone")))[0], [])

    def test_every_field_is_asked_for_by_name(self):
        for k in ("Says", "Means", "Frame", "Moves", "Camera"):
            for v in (None, "<fill this in>"):
                e = strict(film((2, k, v))); self.assertTrue(any("Home" in x and f"`- {k}:`" in x for x in e), (k, v, e))

    def test_a_placeholder_is_not_an_answer(self):
        for v in ("N/A", "tbd", "TODO", "...", "-", "none", "?", "the viewer sees <what>"): self.one(strict(film((1, "Means", v))), "Ledger", "`- Means:`", "not filled in")
        for v in ("lead <what> -> follow <what> -> rest 0.6 s", "lead tbd -> follow the lamp -> rest 0.6 s"): self.one(strict(film((1, "Moves", v))), "Ledger", "`- Moves:`", "not filled in")
        self.assertEqual(strict(film((1, "Means", "none of this can wait"), (1, "Moves", "lead the todo card drops -> follow the lamp -> rest 0.6 s"))), [])

    def test_two_answers_to_one_field(self):
        for k, a, b in (("Camera", "push", "punch"), ("Frame", "top-down", "macro"), ("Moves", "lead the pen", "follow the lamp"), ("Means", "he is late", "he is tired")):
            self.one(strict(film((1, k, f"{a}\n- {k}: {b}"))), "Ledger", f"`- {k}:`", "2 times", "one")

    def test_a_field_may_run_on_to_the_next_line(self):
        two = dict(zip("ab", SAYS))
        for says in ("{a}\n  {b}", "\n  - {a}\n  - {b}", "{a}\n{b}"): self.assertEqual(strict(film((1, "Says", says.format(**two)), (2, "Says", "none"))), [], says)
        self.assertEqual(strict(film((1, "Moves", "lead the pen writes\n  -> follow the lamp 3 f later\n  -> rest 0.6 s"))), [])
        self.assertEqual(strict(film((1, "Says", SAYS[0] + "\n  A beautiful night fades.")), "\n".join([SAYS[0], "A beautiful night fades.", *SAYS[1:]])), [])

    def test_field_names_in_any_case(self):
        for t in (film(), film((1, "Says", "none"))):                                   # good stays good, wrong stays wrong
            for change in (str.lower, str.upper): self.assertEqual(strict(re.sub(r"^- [A-Z]\w+:", lambda m: change(m[0]), t, flags=re.M)), strict(t))
        self.one(strict(film((1, "Camera", "push\n- camera: punch"))), "Ledger", "2 times")

    # ---- the sheet, start and end, and causes
    SHEET = """## Sheet
- Style: sketch to real
- Build: lamp 700 x 420 px, cord 6 px, lit #D9652B, shade #8E3A12, swings 4 degrees when hit
- Light: from 10 o'clock, shadow 40 px
- Layers: far window 0.3 · middle lamp 1 · near pen 1.6
- Motion: arrive 0.36 s, land 0.18 s, leave 0.2 s
- Sound: paper and wood, never a whoosh
"""
    def exact(self, *changes, sheet=None):
        t = film(*changes).replace("## Beats\n", (self.SHEET if sheet is None else sheet) + "## Beats\n").replace("the lamp 700 px wide", "the lamp 640 -> 700 px wide"); n = iter(range(99))
        t = re.sub(r"the lamp moves · `drop` 0.36 s", lambda m: f"the lamp lights page{next(n)} · `drop` 0.36 s · by: his hand", t); return re.sub(r"(?m)^(- Camera: \w+)$", r"\1 1.00 -> 1.08", t)
    def judged(self, t): return S.check(t, strict=True, script="\n".join(SAYS), exact=True)[0]

    def test_an_exact_film_passes(self): self.assertEqual(self.judged(self.exact()), [])

    def test_filler_does_not_pass(self):
        """a film whose every event read "the note moves a little" once passed"""
        t = re.sub(r"the lamp lights page\d+", "the lamp moves a little", self.exact()); e = self.judged(t); self.assertEqual((sum('says "a little"' in x for x in e), sum("same event" in x for x in e)), (12, 11))

    def test_every_missing_number_is_named(self):
        t = self.exact()
        for bad, word in ((t.replace(" · by: his hand", "", 1), "what caused it"), (t.replace("by: his hand", "by: <what>", 1), "what caused it"), (t.replace("640 -> 700", "700", 1), "nothing in Picture changes"), (t.replace("push 1.00 -> 1.08", "push", 1), "no start and end"),
                          (t.replace(", shade #8E3A12", ""), "1 colours"), (t.replace("far window 0.3 · ", ""), "three speeds"), (t.replace("arrive 0.36 s, ", ""), "three numbers"), (t.replace("from 10 o'clock, shadow 40 px", "soft"), "Light has no number"), (t.replace("- Sound: paper and wood, never a whoosh\n", ""), "`- Sound:`")):
            self.one(self.judged(bad), word)
        self.assertEqual(self.judged(t.replace("push 1.00 -> 1.08", "still", 1)), []); self.assertEqual(self.judged(t.replace("1.00 -> 1.08", "x 540 → 760", 1)), [])
        self.one(self.judged(self.exact(sheet="")), "no `## Sheet`")

    def test_a_silent_event_needs_no_cue(self):
        t = self.exact(); times = [float(x) for x in re.findall(r"^- ([\d.]+) ", t, re.M)]; cues = {"cues": [{"t": x} for x in times[1:]]}; judge = lambda s: [e for e in S.check(s, cues, True, "\n".join(SAYS), True)[0] if "no cue" in e]
        loud = re.sub(r"(?m)^(- [\d.]+ .*?)( · sound: .*)?$", r"\1 · sound: tap", t); self.assertEqual(len(judge(loud)), 1); self.assertEqual(judge(loud.replace("sound: tap", "sound: none", 1)), [])

    def test_who_needs_the_sheet(self):
        with tempfile.TemporaryDirectory() as d:
            f = Path(d); self.assertTrue(S.exact(f, film())); (f / "gates.json").write_text(json.dumps({"shots": [{"by": "user", "verdict": "pass"}]})); self.assertFalse(S.exact(f, film())); self.assertTrue(S.exact(f, self.SHEET))
            (f / "gates.json").unlink(); (f / "brief.md").write_text("- Input: footage\n"); self.assertFalse(S.exact(f, film()))

    # ---- script line -> Says
    def test_a_missing_line_is_quoted(self):
        self.one(strict(film(), "\n".join([*SAYS, "Try it tonight."])), "line 5", "Try it tonight.")
        self.one(strict(film((3, "Says", "none"))), "line 3", SAYS[2])

    def test_a_changed_word_is_a_missing_line(self):
        self.one(strict(film((1, "Says", "The shopkeeper writes his books by hand every night."))), "line 1", SAYS[0])

    def test_blank_lines_and_a_bom_do_not_count(self):
        self.assertEqual(strict(film(), "\ufeff" + "\n\n".join(SAYS) + "\n"), [])

    def test_several_sentences_in_one_shot(self):
        self.assertEqual(strict(film((1, "Says", SAYS[0] + " " + SAYS[1]), (2, "Says", "none"))), [])
        self.assertEqual(strict(film((1, "Says", SAYS[0] + "\n- Says: " + SAYS[1]), (2, "Says", "none"))), [])

    def test_one_sentence_over_two_shots(self):
        self.assertEqual(strict(film((1, "Says", "The shopkeeper writes his accounts"), (2, "Says", "by hand every night. " + SAYS[1]))), [])
        self.assertEqual(strict(film((2, "Says", SAYS[0] + " " + SAYS[1]))), [])           # or said again in the second shot

    def test_quotes_dashes_and_urdu_letters_from_another_keyboard(self):
        lines = ["“It’s late” — he says, don’t wait.", *SAYS[1:]]
        self.assertEqual(strict(film((1, "Says", '"It\'s late" - he says, don\'t wait')), "\n".join(lines)), [])
        self.assertEqual(strict(film((3, "Says", "دكان بند هو چكي هے")), "\n".join(SAYS)), [])         # Arabic kaf, heh and yeh
        self.assertEqual(strict(film((3, "Says", "دُکان بند ہو چکی ہے"))), [])                               # with a vowel mark

    def test_wrong_order_says_so(self):
        e = strict(film((1, "Says", SAYS[1]), (2, "Says", SAYS[0]))); self.one(e, "order")

    def test_a_short_line_does_not_hide_behind_a_later_word(self):
        e = strict(film(), "\n".join([SAYS[0], "Home.", *SAYS[1:]])); self.one(e, "line 2", "Home.")

        self.assertIn("in no `Says:`", e[0])                                            # it is part of line 3, not out of order

    def test_a_sentence_said_again_does_not_push_out_the_one_between(self):
        self.assertEqual(strict(film((1, "Says", SAYS[0] + " Stop."), (2, "Says", SAYS[0] + " " + SAYS[1])), "\n".join([SAYS[0], "Stop.", *SAYS[1:]])), [])

    def test_a_line_written_twice_must_be_said_twice(self):
        lines = "\n".join([*SAYS, "Stop.", "Stop."])
        self.one(strict(film((4, "Says", SAYS[3] + " Stop.")), lines), "Stop.", "in no `Says:`"); self.assertEqual(strict(film((4, "Says", SAYS[3] + " Stop. Stop.")), lines), [])

    def test_a_sentence_the_user_took_out_of_the_script(self):
        self.one(strict(film(), "\n".join(SAYS[:1] + SAYS[2:])), "Home", "children", "not in script.txt")
        e = strict(film(), ""); self.assertEqual(len(e), 4, e)                          # an empty script.txt does not silence it

    def test_no_script_is_never_silent(self):
        self.one(S.check(film(), strict=True)[0], "script.txt")
        self.assertEqual(strict(film(*((i, "Says", "none") for i in (1, 2, 3, 4))), ""), [])

    def test_the_users_own_words_are_not_mood_words(self):
        line = "The night fades and a beautiful morning comes."
        self.assertEqual(strict(film((1, "Says", line)), "\n".join([line, *SAYS[1:]])), [])

    def test_saying_the_thread_is_not_showing_it(self):
        t = film((2, "Says", "His lamp is off."), (2, "Means", "the lamp was his only friend")); a, b = t.split("### 2.25"); b, c = b.split("### 4.50")
        for x, y in (("- Picture: the lamp", "- Picture: the door"), ("the lamp moves", "the door moves"), ("- From: the lamp", "- From: the door")): b = b.replace(x, y)
        self.assertTrue(any("Home: the thread" in e for e in S.check(a + "### 2.25" + b + "### 4.50" + c)[0]))

    # ---- Means
    def test_means_that_says_it_again(self):
        for says, means in ((SAYS[0], "The shopkeeper is writing his accounts at night"), ("دکان بند ہو چکی ہے۔", "دکان اب بند ہے"), ("Rain.", "rain"), ("Dukan band ho chuki hai.", "dukan ab band hai")):
            e = strict(film((1, "Says", says), (1, "Means", means)), "\n".join([says, *SAYS[1:]])); self.one(e, "Ledger", "says the sentence again; what should the viewer understand?")

    def test_a_shared_name_is_not_a_repeat(self):
        for says, means in (("Meet Ali.", "this is Ali"), ("Ali Khan waits.", "Ali Khan is tired"), ("علی آ گیا۔", "علی کو دیر ہو گئی"), ("Ali has no umbrella.", "Ali will be wet and late for his mother")):
            self.assertEqual(strict(film((1, "Says", says), (1, "Means", means)), "\n".join([says, *SAYS[1:]])), [], (says, means))

    # ---- Frame
    def test_unknown_frame_lists_the_twelve(self):
        e = strict(film((1, "Frame", "wide"))); self.one(e, "Ledger", '"wide"', *S.FRAMES); self.assertEqual(len(S.FRAMES), 12)

    def test_frame_may_carry_a_note(self):
        self.assertEqual(strict(film((1, "Frame", "`Top-down`, the desk from above"))), [])

    def test_taste_never_stops_a_film(self):
        for t in (film((2, "Frame", "top-down")), film((1, "Frame", "headline-over-object"), (3, "Frame", "headline-over-object")), film((2, "Camera", "push"), (3, "Camera", "push"))): self.assertEqual(strict(t), [])

    def test_neighbours_with_the_same_frame_are_noted(self):
        e = notes(film((2, "Frame", "top-down"))); self.assertTrue(any("Ledger" in x and "Home" in x and "top-down" in x for x in e), e)

    def test_headline_over_object_once(self):
        e = notes(film((1, "Frame", "headline-over-object"), (3, "Frame", "headline-over-object"))); self.assertTrue(any("once" in x and "Shutter" in x for x in e), e)

    def test_one_frame_that_fills_the_film_is_noted(self):
        self.one(notes(film((3, "Frame", "top-down"))), "top-down", "50 %", "35 %")
        self.assertEqual(notes(film(n=2)), [])                    # two shots cannot stay under 35 %

    # ---- Moves
    def test_moves_needs_lead_and_follow(self):
        for bad, word in (("the pen writes -> follow the lamp -> rest 0.6 s", "lead"), ("lead the rest of the pen -> rest 0.6 s", "follow"), ("lead -> follow the lamp -> rest 0.6 s", "lead")):
            self.one(strict(film((1, "Moves", bad))), "Ledger", f"`{word}")

    def test_moves_with_other_separators(self):
        for ok in ("Lead: the pen; follow: the lamp; rest: 0.6 s", "lead the pen → follow the lamp → rest for 0.6s", "lead the pen, follow the lamp, rest 0.6 s"):
            self.assertEqual(strict(film((1, "Moves", ok))), [], ok)

    def test_a_rest_says_what_keeps_moving(self):
        """the owner, 2026-12-28: a motion graphic never stands still. Any length is fine; the page says what goes on meanwhile"""
        t = film((1, "Moves", "lead the pen -> follow the lamp -> rest 2 s")); self.assertEqual(strict(t), []); self.one(notes(t), "Ledger", "keeps moving")
        self.assertEqual(notes(film((1, "Moves", "lead the pen -> follow the lamp -> rest 2 s while the ink spreads"))), [])
        for calm in ("calm because he is alone", "`calm because he is alone`"): self.assertEqual(notes(t.replace("- Pace: about 9 new pictures", f"- Pace: {calm}")), [])

    # ---- Camera
    def test_camera_names(self):
        self.one(strict(film((1, "Camera", "drone"))), "Ledger", '"drone"', *S.CAMERAS)
        self.assertEqual(strict(film((1, "Camera", "`Punch` to the pen, 0.45 s"))), [])

    def test_camera_three_times_running(self):
        self.assertEqual(strict(film((2, "Camera", "push"))), [])
        self.one(notes(film((2, "Camera", "push"), (3, "Camera", "push"))), "Shutter", "push", "three")

    # ---- the page the model reads
    def test_the_page_and_the_checker_agree(self):
        page = (ROOT / "references/film-spec.md").read_text(encoding="utf-8"); three, four = page.split("\n## 3.")[1].split("\n## 4.")[:2]
        self.assertEqual(set(re.findall(r"`([\w-]+)`", three.split("- `Frame:`")[1].split("\n- `")[0])), set(S.FRAMES))
        table = four.split("| Feeling |")[1].split("\n## ")[0]
        for c in S.CAMERAS: self.assertIn(f"`{c}", table)
        shot = re.search(r"```\n(### .+?)```", three, re.S)[1]; a, b = map(float, re.match(r"### ([\d.]+)-([\d.]+)", shot).groups())
        first, rest = film(n=4).split("### 2.25")[0], shot; says = re.search(r"- Says: (.+)", shot)[1]
        head = first.replace("9 s", f"{b:g} s").replace("0.00-2.25", f"0.00-{a:.2f}").replace("- Frame: top-down", "- Frame: macro").replace("- Says: " + SAYS[0], "- Says: none"); head = re.sub(r"^- 1\.50 the lamp moves.*\n", "", head, flags=re.M)
        self.assertEqual(S.check(head + rest, strict=True, script=says)[0], [])

    # ---- the command
    def test_old_films_pass_as_before(self):
        for n in ("karak", "barish"):
            for extra in ((), ("--strict", "auto")): c, out = cli(ROOT / f"film/{n}/spec.md", "--cues", ROOT / f"film/{n}/cues.json", *extra); self.assertEqual(c, 0, out)
            self.assertEqual(cli(ROOT / f"film/{n}/spec.md", "--strict")[0], 1)

    def test_strict_auto_wakes_up_with_a_brief(self):
        with tempfile.TemporaryDirectory(prefix="نئی فلم ") as d:
            f = Path(d); (f / "spec.md").write_text(film((3, "Says", "none")), encoding="utf-8"); (f / "script.txt").write_text("\n".join(SAYS), encoding="utf-8")
            c, out = cli(f / "spec.md", "--strict", "auto"); self.assertEqual(c, 0, out); self.assertIn("strict: off", out)
            (f / "brief.md").write_text("- Input: topic", encoding="utf-8")
            for a in ((f / "spec.md", "--strict", "auto"), ("--strict", f / "spec.md"), (f / "spec.md", "--strict")): c, out = cli(*a); self.assertEqual(c, 1, out); self.assertIn(SAYS[2], out)
            self.assertEqual(cli(f / "spec.md")[0], 0)
            (f / "script.txt").unlink(); c, out = cli(f / "spec.md", "--strict"); self.assertEqual(c, 1); self.assertIn("script.txt", out)

    def test_a_file_that_cannot_be_read_is_one_plain_sentence(self):
        with tempfile.TemporaryDirectory(prefix="نئی فلم ") as d:
            f = Path(d); (f / "bad.md").write_bytes(b"\xe9\xe8 not utf-8")
            for p, word in ((f / "spec.md", "missing"), (f, "folder"), (f / "bad.md", "UTF-8")):
                c, out = cli(p, "--strict"); self.assertEqual((c, len(out.splitlines())), (1, 1), out); self.assertIn(word, out); self.assertNotIn("Traceback", out)

    def test_a_script_in_utf16(self):
        with tempfile.TemporaryDirectory() as d:
            f = Path(d); (f / "spec.md").write_text(film(), encoding="utf-8"); (f / "brief.md").write_text("- Input: footage\n")
            for enc, bom in (("utf-16-le", b"\xff\xfe"), ("utf-16-be", b"\xfe\xff")):
                (f / "script.txt").write_bytes(bom + "\r\n".join(SAYS).encode(enc)); c, out = cli(f / "spec.md", "--strict"); self.assertEqual(c, 0, out)

    def test_cues_without_a_named_sound_are_not_run(self):
        with tempfile.TemporaryDirectory() as d:
            f = Path(d); (f / "spec.md").write_text(film(), encoding="utf-8"); (f / "cues.json").write_text(json.dumps({"cues": [{"t": 0.}]}), encoding="utf-8")
            c, out = cli(f / "spec.md", "--cues", f / "cues.json"); self.assertEqual(c, 0); self.assertIn("sound: NOT RUN (no event names a sound)", out)
            (f / "spec.md").write_text(film().replace("- 0.00 the lamp moves · `drop` 0.36 s", "- 0.00 the lamp moves · `drop` 0.36 s · sound: click"), encoding="utf-8")
            self.assertNotIn("NOT RUN", cli(f / "spec.md", "--cues", f / "cues.json")[1])


if __name__ == "__main__":
    unittest.main()
