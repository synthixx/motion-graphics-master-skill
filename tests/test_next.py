"""start.py next: one command says which of the seven steps a film is at, and prints only that step's card (v16, A3 and A6)."""
import itertools
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "film")]
import greenlight as gl
import spec_check
import start
import step_check

CARDS = ("brief", "prompt", "story", "script", "score", "visuals", "sheet", "shots", "edit", "narration", "stills", "motion", "finish", "producer")
STEPS = (ROOT / "references/steps.md").read_text(encoding="utf-8") if (ROOT / "references/steps.md").is_file() else ""
TEXT = dict(zip(*[iter(re.split(r"^## ([a-z]+)\n", STEPS, flags=re.M)[1:])] * 2))
BRIEF = {"Input": "topic", "Given": '"a short film about Tally, my app that adds up the day"', "Mode": "ask", "Viewer": "a shopkeeper who writes his accounts at night", "Problem": "he is still adding when the street is dark",
         "After": "he tries it tonight", "Format": "1080x1920", "Length": "12 s", "Voice": "none", "Language": "English", "Look": "the house look, green", "Real": "none", "Keep": "none", "Guessed": "Voice"}
STORY = "".join(f"## Idea {n} · {k}\n- Person: Karim at his counter\n- Pressure: home is waiting\n- Turn: he says the sum aloud\n- Last picture: the lamp goes out early\n- Only here: only a till that closes itself\n\n"
                for n, k in ((1, "object"), (2, "day"), (3, "words"))) + "- Chosen: 1 because the number can travel through every shot\n- Facts: none\n"
LINES = ("Closing time again.", "Still adding by hand?", "Say it once.", "Tally writes it down.", "Go home.")
PROMPT = "".join(f"- {k}: {v} [guess]\n" for k, v in {**dict.fromkeys(step_check.PROMPT, "a till that closes itself"), "Colour": "ground #FBFDFB, pill #00A05A, ink #0B1613", "Type": "Geist 600, 3 %, written on the pill", "Motion": "lands in 0.36 s"}.items())
PLACES = (("on the pill", "sinks in with it, 0.3 s"), None, ("under the thumb", "pushed aside by the press, 0.2 s"), ("along the edge of the card", "runs with the total, 0.4 s"), None)
def cards(lines, sees=(), places=()): return "".join(f'## S{n} · "{l}"\n' + "".join(f"- {k}: {v}\n" for k, v in {"Sense": "the day is not over", "See": see, "Event": f"{see} waits -> it is pressed -> the day is closed", "Words": f'"{l}" · {w[0]} · 3 % · {w[1]}' if w else "none", "Tie": "the pill goes on", "Not": "a calculator",
    "Prompt": "the pill 60 % wide, #00A05A, lands in 0.36 s", "Real": "built: matt green enamel", **({"Showpiece": "300 bills fold into the pill · one press is enough"} if n == 3 else {}), "Mute": "pass, it closes", "Noun": "pass, no calculator", "Neighbour": "pass, nearer", **({} if n in (2, 4) and n < len(lines) else {"Option B": "a lamp goes out", "Option C": "a door falls shut"})}.items()) + "\n"
    for n, (l, see, w) in enumerate(itertools.zip_longest(lines, sees or ["a pill"] * len(lines), places), 1))
VISUALS = cards(LINES, ("a pill", "a till", "a thumb", "a card", "a street"), PLACES)
SHOTS = (("The line", LINES[0], "the day is over, the work is not", "type-only", "push", "", "the pill rises"), ("The sum", LINES[1], "every evening costs him an hour", "macro", "punch", "- From: the pill, same place, same size\n", "a digit rolls"),
         ("The button", LINES[2], "speaking replaces the pen", "in-hand", "follow", "- From: the pill is the button now\n", "the button sinks"), ("The card", LINES[3], "nothing is left to do", "off-centre", "glide", "- From: the button opens\n", "the total lands"),
         ("The mark", LINES[4], "the evening belongs to him", "full-bleed", "still", "- From: the card closes to the pill\n", "the pill becomes the mark"))
SPEC = """# Film: Tally

- Length: 12 s · {size} · 30 fps
- Story: Karim adds up his day by hand until the number adds itself
- Thread: pill (a word, a button, a card, the mark)
- Grid: 75 BPM (beat 0.8 s, b1 = 0.8)
- World: near-white; glass; Geist; follows; springs; clicks
- Pace: 12 new pictures
- Look: #FBFDFB ground, #00A05A pill, #0B1613 ink
- Never: bounce

## Sheet
- Style: clean product
- Build: pill 700 x 260 px, corner 130 px, lit #00C46E, shade #007A44, sinks 6 % when pressed
- Light: from 10 o'clock, shadow 26 px down and 60 px soft
- Layers: far glow 0.3 · middle pill 1 · near words 1.5
- Motion: arrive 0.36 s, land 0.18 s, leave 0.2 s
- Sound: small clicks, never a whoosh

## Beats
""" + "".join(f"""
### {i * 2.4:.2f}-{(i + 1) * 2.4:.2f} · {name}
- Says: {says}
- Cards: S{i + 1}
- Means: {means}
- Frame: {frame}
- Picture: the pill 640 -> 700 px wide at y 900, 260 px high
- Moves: lead {what} (0.36 s) -> follow the words make room 3 f later -> rest 0.6 s
- Camera: {cam} 1.00 -> 1.06
{frm}- {i * 2.4:.2f} b{i * 3} {what} · `drop` 0.36 s · by: the word · sound: click
- {i * 2.4 + 1.2:.2f} b{i * 3 + 1.5:g} the words of {name} settle · `start` 0.3 s · by: {what}
""" for i, (name, says, means, frame, cam, frm, what) in enumerate(SHOTS))
CUES = {"dur": 12, "cues": [{"t": round(i * 2.4, 2), "file": "audio/click.wav", "db": -18} for i in range(5)]}
SCORE = "# Score\n- Changed: <open>\n| 0.0-2.0 | one thing falls | |\n"
FFMPEG = shutil.which("ffmpeg") and shutil.which("ffprobe")


class Film(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory(); self.addCleanup(t.cleanup); self.d = Path(t.name).resolve() / "Karim's film"; (self.d / "out").mkdir(parents=True)

    def put(self, name, text=""): p = self.d / name; p.parent.mkdir(exist_ok=True); p.write_text(text, encoding="utf-8")
    def brief(self, **k): self.put("brief.md", "".join(f"- {a}: {b}\n" for a, b in {**BRIEF, **k}.items())); self.put("prompt.md", PROMPT)
    def yes(self, gate, *by, **k):
        for b in by or ("producer", "user"): gl.record(self.d, gate, b, **{"verdict": "pass", "why": "one person", "weakest": "shot 3", "said": "haan" if b == "user" else None, **k})
    def next(self): return start.guide(self.d)
    def at(self, n, card=None):
        """the film is at step n and only the named card is shown"""
        t = self.next(); self.assertTrue(t.startswith(f"Step {n} of 7 · "), t[:300])
        shown = [c for c in CARDS if TEXT[c].splitlines()[0] in t]; self.assertEqual(shown, [card] if card else [], t[:600]); return t
    def upto(self, n, **k):
        """everything before step n is finished"""
        self.brief(**k)
        if n > 2: self.put("story.md", STORY); self.yes("story")
        if n > 3: self.put("script.txt", "\n".join(LINES) + "\n"); self.put("visuals.md", VISUALS)
        if n > 4: self.put("spec.md", SPEC.format(size=k.get("Format", BRIEF["Format"]))); self.put("storyboard.png", "png"); self.yes("shots")
        if n > 5: self.put("film.mjs", "export default {}"); [self.put(f"out/still_{i}.00.jpg", f"jpg{i}") for i in range(3)]; self.yes("stills")
        if n > 6: self.put("cues.json", json.dumps(CUES)); self.put("out/mix.wav", "wav"); self.put("out/draft.mp4", "mp4")
    def film(self, size="1080x1920", dur=12):
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"color=c=white:s={size}:r=5:d={dur}", "-pix_fmt", "yuv420p", "-preset", "ultrafast", str(self.d / "out/film.mp4")], check=True)


class Next(Film):
    def test_an_empty_folder_is_step_one(self):
        t = self.at(1, "brief"); self.assertIn("brief.md", t); self.assertIn("step_check.py", t); self.assertIn("--step brief", t)
        self.d = self.d.parent / "not made yet"; self.at(1, "brief"); self.assertFalse(self.d.exists(), "next only looks")

    def test_every_finished_file_moves_it_on(self):
        self.brief(); (self.d / "prompt.md").unlink(); t = self.at(1, "prompt"); self.assertIn("--step prompt", t); self.put("prompt.md", PROMPT.replace("[guess]", "", 1)); self.assertIn("has no mark", self.at(1, "prompt")); self.put("prompt.md", PROMPT); self.assertIn("Done: brief", self.at(2, "story"))
        self.put("story.md", STORY); t = self.at(2, "producer"); self.assertIn("ask", t); self.assertIn("--gate story", t)
        self.yes("story", "producer"); t = self.at(2); self.assertIn("--by user", t); self.assertIn("--said", t)
        self.yes("story", "user"); self.at(3, "script")
        self.put("script.txt", "\n".join(LINES)); t = self.at(4, "score"); self.assertIn("--step score", t); self.put("score.md", SCORE); self.assertIn("last column is empty", self.at(4, "score")); self.put("score.md", SCORE.replace("| |", "| the kettle tips over |").replace("<open>", "kettle")); t = self.at(4, "visuals"); self.assertIn("--step visuals", t); self.assertNotIn("Then the producer", t); self.put("visuals.md", VISUALS); self.at(4, "sheet")
        self.put("spec.md", SPEC.format(size="1080x1920").replace("- Cards: S2\n", "")); self.assertIn("no `- Cards:`", self.at(4, "shots")); self.put("spec.md", SPEC.format(size="1080x1920")); self.assertIn("storyboard.png", self.at(4, "shots").split("**One job.**")[0])
        self.put("storyboard.png", "png"); self.at(4, "producer"); self.yes("shots"); self.at(5, "stills")
        self.put("film.mjs", "export default {}"); [self.put(f"out/still_{i}.00.jpg", f"jpg{i}") for i in range(3)]; self.at(5, "producer"); self.yes("stills"); self.at(6, "motion")
        self.put("cues.json", json.dumps(CUES)); self.put("out/mix.wav", "wav"); self.assertIn("out/draft.mp4", self.at(6, "motion").split("**One job.**")[0])
        self.put("out/draft.mp4", "mp4"); self.assertIn("Done: brief, story, script, shots, stills, motion and sound", self.at(7, "finish"))

    @unittest.skipUnless(FFMPEG, "no ffmpeg")
    def test_the_end_needs_the_whole_film_and_the_producer(self):
        self.upto(7); self.put("out/film.mp4", "half a file"); self.assertIn("cannot be read", self.at(7, "finish")); self.film("540x960"); self.assertIn("540x960", self.at(7, "finish"))
        self.film(dur=2); self.assertIn("2.0 s", self.at(7, "finish"))
        self.film(); self.assertIn("--gate film", self.at(7, "producer")); self.yes("film", "producer"); t = self.next(); self.assertTrue(t.startswith("All 7 steps are done"), t); self.assertIn("shot 3", t); self.assertIn("verdicts.md", t)
        os.utime(self.d / "film.mjs", (time.time() + 60,) * 2); self.assertIn("older than film.mjs", self.at(7, "finish"))
        os.utime(self.d / "film.mjs", (time.time() - 60,) * 2); os.utime(self.d / "out/film.mp4", (time.time() - 30,) * 2); [os.utime(self.d / n, (time.time() + 60,) * 2) for n in ("out/draft.mp4", *(f"out/still_{i}.00.jpg" for i in range(3)))]; self.assertIn("older than spec.md", self.at(7, "finish"))

    def test_auto_does_not_wait_for_the_user(self):
        self.brief(Mode="auto"); self.put("story.md", STORY); self.yes("story", "producer"); self.at(3, "script")

    def test_a_changed_spec_goes_back_to_step_four(self):
        self.upto(7); self.at(7, "finish"); self.put("spec.md", SPEC.format(size="1080x1920").replace("a digit rolls", "a digit turns")); self.assertIn("spec.md changed after the yes", self.at(4, "producer"))
        self.put("spec.md", SPEC.format(size="1080x1920").replace("Frame: macro", "Frame: drone")); self.assertIn("not a name we know", self.at(4, "shots"))

    def test_a_line_changed_late_reaches_the_film(self):
        """the user changes one line of a finished film: the old stills, draft and film do not show it, whoever says yes to them again"""
        ahead = lambda n, s: os.utime(self.d / n, (time.time() + s,) * 2)
        self.upto(7); self.put("spec-final.md", SPEC.format(size="1080x1920")); ahead("spec-final.md", 5); self.at(7, "finish"); self.put("spec.md", SPEC.format(size="1080x1920").replace("a digit rolls", "a digit turns")); ahead("spec.md", 10); self.at(4, "producer"); self.yes("shots")
        t = self.at(5, "stills").split("**One job.**")[0]; self.assertIn("older than spec.md", t); [(self.put(f"out/still_{i}.00.jpg", f"new{i}"), ahead(f"out/still_{i}.00.jpg", 20)) for i in range(3)]; self.at(5, "producer"); self.yes("stills")
        t = self.at(6, "motion"); self.assertIn("out/draft.mp4 is older than spec.md", t); self.assertIn('/spec.md" --strict --cues', t, "the copy was made of the page before"); ahead("out/draft.mp4", 20); self.at(7, "finish")

    def test_a_changed_sentence_is_spoken_again(self):
        self.upto(5, Voice="am_liam"); self.voice(11); self.at(5, "stills"); os.utime(self.d / "script.txt", (time.time() + 9,) * 2); t = self.at(4, "shots").split("**One job.**")[0]; self.assertIn("script.txt changed after words.json", t); self.assertIn("voice.py", t)
        self.upto(5, Voice="user", Input="voice"); os.utime(self.d / "script.txt", (time.time() + 9,) * 2); self.at(5, "stills")      # there the script is written down from the recording

    def test_a_redo_shows_the_step_again_until_something_changed(self):
        self.brief(); self.put("story.md", STORY); self.yes("story", "producer", verdict="redo", why="nobody would retell it"); self.assertIn("nobody would retell it", self.at(2, "story"))
        self.put("story.md", STORY.replace("aloud", "to his son")); self.at(2, "producer"); self.yes("story", "producer"); self.yes("story", "user", verdict="redo", said="koi aur idea"); self.assertIn("koi aur idea", self.at(2, "story"))
        self.put("story.md", STORY.replace("aloud", "to the cat")); self.at(2, "producer")

    def test_new_stills_answer_a_redo(self):
        self.upto(6); self.yes("stills", "producer", verdict="redo"); self.at(5, "stills"); self.put("out/still_9.00.jpg", "new"); self.at(5, "producer")

    def test_an_older_film_has_no_steps(self):
        for f in (ROOT / "film/karak", ROOT / "film/barish"):
            r = subprocess.run([sys.executable, str(ROOT / "film/start.py"), "next", str(f)], capture_output=True, text=True, encoding="utf-8"); self.assertEqual(r.returncode, 0, r.stderr); self.assertIn("older film: no steps", r.stdout); self.assertNotIn("Step ", r.stdout)
        self.put("plan.md", "# a film of the classic pipeline"); self.assertIn("older film: no steps", self.next())

    def test_the_command_line(self):
        cli = lambda f: subprocess.run([sys.executable, str(ROOT / "film/start.py"), "next", str(f)], capture_output=True, encoding="utf-8", env={**os.environ, "PYTHONIOENCODING": "cp1252"})
        self.brief(Given='"دکان کی فلم بناؤ ۔ words" (chat)', Viewer="everyone"); r = cli(self.d); self.assertEqual(r.returncode, 0, r.stderr); self.assertIn("name one person", r.stdout)
        r = cli(self.d / "brief.md"); self.assertEqual(r.returncode, 1); self.assertIn("not a folder", r.stdout + r.stderr); self.assertNotIn("Traceback", r.stderr)
        self.put("story.md", STORY); self.brief(); self.put("gates.json", "{"); r = cli(self.d); self.assertEqual(r.returncode, 1); self.assertIn("gates.json cannot be read", r.stdout + r.stderr); self.assertNotIn("Traceback", r.stderr)

    def test_commands_can_be_pasted(self):
        self.brief(Format="1920x1080", Length="20 s"); self.put("story.md", STORY); self.yes("story"); self.put("script.txt", "\n".join(LINES)); self.put("visuals.md", VISUALS); t = self.at(4, "sheet")
        self.assertIn(f'"{(ROOT / "film/start.py").as_posix()}"' if " " in str(ROOT) else (ROOT / "film/start.py").as_posix(), t); self.assertIn(f'new "{self.d.as_posix()}" --bpm 80 --dur 20 --size 1920x1080', t); self.put("spec.md", SPEC.format(size="1920x1080")); self.assertIn(f'board.py "{self.d.as_posix()}"', self.at(4, "shots")); (self.d / "spec.md").unlink()
        self.assertNotRegex(t, r"(?<![\w/])S/"); (self.d.parent / "x S").mkdir(); self.d = self.d.rename(self.d.parent / "x S/film"); self.assertIn(f'new "{self.d.as_posix()}" --bpm', self.next()); t = t; self.assertNotIn("<film>", t); self.assertNotIn('" /', t)

    def test_the_sketch_command_fits_the_browser_of_this_computer(self):
        self.upto(4, Input="footage"); self.put("raw_sheet.jpg", "jpg"); self.put("spec.md", SPEC.format(size="1080x1920")); old = start.browser; self.addCleanup(setattr, start, "browser", old)
        for found, want in (("C:/x/chrome.exe", "--channel chrome --full-page"), ("C:/x/msedge.exe", "--channel msedge --full-page"), ("/home/x/.cache/ms-playwright", "screenshot --full-page")): start.browser = lambda: found; self.assertIn(want, self.next())

    def test_the_wrong_shape_is_named(self):
        self.upto(4, Format="1920x1080"); self.put("spec.md", SPEC.format(size="1080x1920")); self.put("storyboard.png", "png"); self.assertIn("1920x1080", self.at(4, "shots").split("**One job.**")[0]); self.put("spec.md", SPEC.format(size="1920x1080")); self.at(4, "producer")

    def test_form_text_left_standing_is_not_an_answer(self):
        self.upto(4); self.put("spec.md", SPEC.format(size="1080x1920").replace("Karim adds up", "<one sentence>, adds up")); self.put("storyboard.png", "png"); self.assertIn("<one sentence>", self.at(4, "sheet")); self.put("spec.md", SPEC.format(size="1080x1920").replace("a digit rolls", "<what> rolls")); self.assertIn("<what>", self.at(4, "shots")); self.put("script.txt", "<line 1, the hook>\nGo home.\n"); self.assertIn("<line 1, the hook>", self.at(3, "script"))

    def test_the_placeholder_film_is_not_a_still(self):
        self.upto(5); subprocess.run([sys.executable, str(ROOT / "film/start.py"), "new", str(self.d)], check=True, capture_output=True); [self.put(f"out/still_{i}.00.jpg", f"jpg{i}") for i in range(3)]
        self.assertIn("placeholder", self.at(5, "stills").split("**One job.**")[0].lower())

    def test_sound_follows_the_spec(self):
        self.upto(7); self.put("cues.json", json.dumps({"dur": 12, "cues": CUES["cues"][:4]})); self.assertIn("no cue in cues.json", self.at(6, "motion")); self.put("cues.json", json.dumps(CUES)); (self.d / "out/mix.wav").unlink(); self.assertIn("mix.py", self.at(6, "motion").split("**One job.**")[0])
        self.put("out/mix.wav", "wav"); self.put("spec-final.md", SPEC.format(size="1080x1920").replace("- 9.60 b12", "- 9.80 b12.25")); self.assertIn("no cue in cues.json", self.at(6, "motion"))      # what was really built is written in a copy: the approved page stays as it is
        self.put("cues.json", json.dumps({"dur": 12, "cues": [*CUES["cues"][:4], {"t": 9.8}]})); os.utime(self.d / "out/mix.wav", (time.time() + 60,) * 2); self.at(7, "finish")

    def test_a_broken_cues_file_is_said_plainly(self):
        self.upto(7); self.put("cues.json", "{oops"); self.assertIn("cues.json cannot be read", self.at(6, "motion"))
        for wrong in ('[]', '{"cues": [{"time": 1}]}'): self.put("cues.json", wrong); self.assertIn("cues.json", self.at(6, "motion").split("**One job.**")[0]); self.assertIn("form", self.next())

    def test_a_voice_is_timed_before_the_shots(self):
        for voice, tool in (("am_liam", "voice.py"), ("user", "align.py")):
            self.upto(4, Voice=voice, Length="3 s"); t = self.at(4, "shots"); self.assertIn("words.json", t.split("**One job.**")[0]); self.assertIn(tool, t)
        self.put("words.json", "{}"); self.assertNotIn("align.py", self.at(4, "sheet"))

    def test_a_voiced_film_does_not_come_out_mute(self):
        self.upto(7, Voice="user"); self.put("words.json", "{}"); self.assertIn("cues.json has no voice", self.at(6, "motion")); self.put("cues.json", json.dumps({**CUES, "voice": {"file": "audio/vo.wav", "at": 0}})); os.utime(self.d / "out/mix.wav", (time.time() + 60,) * 2); self.at(7, "finish")

    def test_a_recording_is_written_down_before_the_story(self):
        self.brief(Input="voice", Voice="user", Language="Urdu"); t = self.at(1, "brief").split("**One job.**")[0]; self.assertIn("align.py", t); self.assertIn("--language ur", t); self.assertNotIn("--script", t); self.assertIn("copy the user's recording to", t); self.assertIn("audio/vo.wav", t)
        self.put("words.json", "{}"); self.at(2, "story"); (self.d / "words.json").unlink(); self.upto(4, Input="voice", Voice="user", Language="Urdu"); self.assertIn("--script", self.at(4, "shots").split("**One job.**")[0])

    def voice(self, end, **k): self.put("words.json", json.dumps({"words": [{"text": "home", "start": end - .4, "end": end}], **k}))

    def test_a_voice_longer_than_the_film_is_not_cut_off(self):
        """mix.py drops every sound behind `dur` without a word"""
        self.upto(4, Voice="user"); self.voice(15.2); t = self.at(4, "sheet"); self.assertIn("--dur 16 ", t); self.assertIn("ends at 15.2 s", t); self.assertIn("words.json", t)
        self.put("spec.md", SPEC.format(size="1080x1920")); self.put("storyboard.png", "png"); self.assertIn("15.2 s", self.at(4, "shots").split("**One job.**")[0]); self.voice(11.8); self.at(4, "producer")
        self.put("words.json", "[]"); self.at(4, "producer"); self.put("words.json", "{oops"); self.at(4, "producer")

    def test_the_sound_is_as_long_as_the_film(self):
        self.upto(7); self.put("cues.json", json.dumps({**CUES, "dur": 9})); os.utime(self.d / "out/mix.wav", (time.time() + 60,) * 2); self.assertIn("`dur` is 9", self.at(6, "motion").split("**One job.**")[0])
        self.brief(Length="9 s"); self.yes("story"); self.yes("shots"); self.yes("stills"); self.assertIn('"dur": 12,', self.at(6, "motion"))      # the approved page counts, not the first wish

    def test_guessed_times_are_replaced_by_the_real_voice(self):
        self.upto(7, Voice="user"); self.put("cues.json", json.dumps({**CUES, "voice": {"file": "audio/vo.wav", "at": 0}})); os.utime(self.d / "out/mix.wav", (time.time() + 60,) * 2)
        self.voice(11, estimated=True); t = self.at(6, "motion").split("**One job.**")[0]; self.assertIn("guess", t); self.assertIn("align.py", t); self.voice(11); self.at(7, "finish")
        self.voice(13.2); self.assertIn("spec-final.md", self.at(4, "shots").split("**One job.**")[0]); self.put("spec-final.md", SPEC.format(size="1080x1920").replace("Length: 12 s", "Length: 14 s").replace("9.60-12.00", "9.60-14.00").replace("- 10.80 b13.5", "- 10.80 b13.5 the pill turns · `start` 0.3 s\n- 12.40 b15.5"))
        self.assertIn("`dur` is 12, the film is 14 s", self.at(6, "motion"))      # moved in the copy: the yes for the shots stays

    def test_the_check_reads_the_page_that_next_reads(self):
        self.upto(6); self.assertIn('/spec.md" --strict --cues', self.next()); self.put("spec-final.md", SPEC.format(size="1080x1920")); self.assertIn('/spec-final.md" --strict --cues', self.next())

    def test_the_user_chooses_the_style(self):
        """a guessed look is a question nobody asked; `you decide`, auto and an edit of footage go on"""
        self.brief(Guessed="Voice, Look"); t = self.at(1, "brief").split("**One job.**")[0]; self.assertIn("assets/styles.jpg", t); self.assertIn("wait", t)
        for ok in (dict(Guessed="Voice"), dict(Guessed="Voice, Look (they said: you decide)"), dict(Guessed="Look", Mode="auto")): self.brief(**ok); self.at(2, "story")
        self.brief(Guessed="Look"); self.put("story.md", STORY); self.at(2, "producer")      # a film that is already past it is not sent back

    def test_the_sheet_comes_before_the_shots(self):
        self.upto(4); s = SPEC.format(size="1080x1920"); t = self.at(4, "sheet"); self.assertNotIn("Then the producer", t); self.assertNotIn("Ready shots", t)
        self.put("spec.md", re.sub(r"## Sheet.*?(?=## Beats)", "", s, flags=re.S)); self.assertIn("no `## Sheet`", self.at(4, "sheet")); self.put("spec.md", s.replace("lit #00C46E, shade #007A44, ", "")); self.assertIn("0 colours", self.at(4, "sheet")); self.put("spec.md", s); self.at(4, "shots")

    def test_a_film_approved_before_the_sheet_goes_on(self):
        old = re.sub(r"## Sheet.*?(?=## Beats)", "", SPEC.format(size="1080x1920"), flags=re.S).replace(" · by: the word", "").replace(" 1.00 -> 1.06", "")
        self.upto(4); self.put("spec.md", old); self.at(4, "sheet"); self.put("storyboard.png", "png"); self.yes("shots"); self.at(5, "stills")

    def test_a_film_from_before_the_prompt_goes_on(self):
        """no prompt.md beside a written story, no visuals.md after a yes to the shots: that film is older than both pages"""
        self.upto(5); [(self.d / n).unlink() for n in ("prompt.md", "visuals.md")]; self.at(5, "stills")
        self.upto(4); (self.d / "prompt.md").unlink(); (self.d / "visuals.md").unlink(); (self.d / "gates.json").unlink(); self.yes("story"); self.at(4, "score")

    def test_choose_from_three_is_not_a_look(self):
        self.brief(Look='"choose from three"'); t = self.at(1, "brief").split("**One job.**")[0]; self.assertIn("ideas.py --worlds 3", t); self.assertIn("the user", t); self.brief(Look="choose from three", Mode="auto"); self.assertIn("choose one yourself", self.at(1, "brief")); self.brief(); self.at(2, "story")

    def test_no_ready_shots_and_no_drawn_icons(self):
        """a new film gets no finished shots, and its small signs are real ones"""
        self.upto(4); self.put("spec.md", SPEC.format(size="1080x1920")); t = self.at(4, "shots"); self.assertNotIn("Ready shots", t); self.assertNotIn("weigh", t)
        self.put("storyboard.png", "png"); self.yes("shots"); self.put("film.mjs", "P.icon(g, 'bell', 1, 2, 3, INK); P.tile(g, 0, 0, 9, { name: 'chat' }); P.icon(g, 'M5 12h14', 0, 0, 9, INK);"); t = self.at(5, "stills"); self.assertIn("built-in signs bell, chat", t)
        self.put("film.mjs", "P.icon(g, 'M5 12h14', 0, 0, 9, INK);"); self.assertNotIn("built-in", self.at(5, "stills"))

    def test_auto_promises_no_user(self):
        self.brief(); self.assertIn("before the user does", self.next()); self.brief(Mode="auto"); self.assertNotIn("before the user does", self.next()); self.put("story.md", STORY); self.assertNotIn("before the user does", self.at(2, "producer"))

    def test_an_urdu_script_comes_through(self):
        self.brief(Input="script", Given='\u200f"دکان بند ہو گئی۔ حساب باقی ہے۔"\u200f', Keep="every word", Language="Urdu"); self.put("story.md", STORY); self.yes("story"); self.put("script.txt", "دکان بند ہو گئی۔\nحساب باقی ہے۔\n"); self.put("visuals.md", cards(("دکان بند ہو گئی۔", "حساب باقی ہے۔"))); self.at(4, "sheet")
        a, b = SHOTS[0][1], SHOTS[1][1]; s = SPEC.format(size="1080x1920").replace(a, "دکان بند ہو گئی۔").replace(b, "حساب باقی ہے۔")
        for n, l in enumerate(LINES[2:], 3): s = s.replace(f"Says: {l}", "Says: none").replace(f"Cards: S{n}", "Cards: none")
        self.put("spec.md", s); self.put("storyboard.png", "png"); self.at(4, "producer")


class Footage(Film):
    def test_the_clip_is_watched_first(self):
        self.put("interview 1.mp4", "mp4"); t = self.at(1, "brief"); self.assertIn("raw_sheet_interview 1.jpg", t); self.assertIn("raw_review.py", t); self.assertIn("speak", t)
        self.brief(Input="footage", Voice="user"); t = self.at(1, "brief"); self.assertIn("raw_sheet_interview 1.jpg", t); self.assertIn("raw_review.py", t)
        self.put("raw_sheet_interview 1.jpg", "jpg"); t = self.at(1, "brief"); self.assertNotIn("raw_sheet_interview 1.jpg", t); self.assertIn("raw_review.py", t); self.put("review/raw_words.json", "{}"); self.at(2, "story")

    def test_a_clip_without_speech_never_waits_for_a_transcript(self):
        self.put("sea.MOV", "mov"); self.brief(Input="footage", Voice="none"); t = self.at(1, "brief"); self.assertIn("raw_sheet_sea.jpg", t); self.assertNotIn("raw_review.py", t); self.put("raw_sheet_sea.jpg", "jpg"); self.at(2, "story")
        self.put("story.md", STORY); self.yes("story"); self.assertIn("empty script.txt", self.at(3, "script")); self.put("script.txt", ""); self.at(4, "edit")
        (self.d / "sea.MOV").unlink(); self.at(4, "edit")      # the clip may lie somewhere else; one sheet is enough then
        (self.d / "raw_sheet_sea.jpg").unlink(); self.assertIn("raw_sheet.jpg", self.at(1, "brief"))

    def test_the_finished_cut_is_not_raw_footage(self):
        self.upto(5, Input="footage"); self.put("raw_sheet.jpg", "jpg"); self.put("cut.mp4", "mp4"); self.at(5, "stills")

    def test_a_video_beside_another_kind_of_film_is_left_alone(self):
        self.put("screen.mp4", "mp4"); self.brief(); self.at(2, "story")

    def test_an_edit_has_the_same_gates_and_its_own_tools(self):
        self.upto(5, Input="footage"); self.put("raw_sheet.jpg", "jpg"); t = self.at(5, "stills"); self.assertIn("creator-raw-motion-edit.md", t); self.assertNotIn("film.mjs is missing", t); [self.put(f"out/still_{i}.00.jpg", f"jpg{i}") for i in range(3)]; self.at(5, "producer"); self.yes("stills")
        self.assertNotIn("cues.json is missing", self.at(6, "motion")); self.put("out/draft.mp4", "mp4"); self.at(7, "finish")

    def test_an_edit_never_gets_the_placeholder_film(self):
        """render.mjs would draw the shape of start.py, and three pictures of it would pass as stills of the clip"""
        self.upto(4, Input="footage"); self.put("raw_sheet.jpg", "jpg"); subprocess.run([sys.executable, str(ROOT / "film/start.py"), "new", str(self.d)], check=True, capture_output=True); self.assertTrue((self.d / "spec.md").is_file()); self.assertEqual([n for n in ("film.mjs", "plate_hero.py", "cues.json") if (self.d / n).exists()], [])
        self.upto(5, Input="footage"); t = self.at(5, "stills").split("**One job.**")[0]; self.assertNotIn("--still", t); self.assertIn("ffmpeg -y -v error -ss", t)

    def test_a_shorter_cut_may_leave_lines_out(self):
        """best line first, the rest left out: script.txt has to follow the cut, or no spec can pass"""
        self.brief(Input="footage", Voice="user"); self.put("raw_sheet.jpg", "jpg"); self.put("review/raw_words.json", "{}"); self.put("story.md", STORY); self.yes("story"); t = self.at(3, "script").split("**One job.**")[0]
        self.assertIn("review/review.md", t); self.assertIn("in the order of the cut", t); self.assertIn("in the order of the cut", TEXT["script"]); self.assertIn("in the order of the cut", TEXT["edit"])

    def test_the_clip_is_read_in_its_own_language(self):
        self.put("clip.mp4", "mp4"); self.assertNotIn("--lang", self.next()); self.brief(Input="footage", Voice="user", Language="Urdu"); self.assertIn("--lang ur", self.at(1, "brief"))

    def test_a_long_voice_gets_the_narration_card(self):
        said = lambda *lines: (self.put("script.txt", "\n".join(lines)), self.put("visuals.md", cards(lines)))
        for length, voice, card in (("40 s", "am_liam", "narration"), ("30 s", "am_liam", "shots"), ("40 s", "none", "shots")):
            self.brief(Length=length, Voice=voice); self.put("story.md", STORY); (self.d / "gates.json").unlink(missing_ok=True); self.yes("story"); said(*(["He writes the day down by hand again, line after line."] * 12 if voice != "none" else ["Go home."])); (self.d / "spec.md").unlink(missing_ok=True); self.put("words.json", "{}"); self.at(4, "sheet"); self.put("spec.md", SPEC.format(size="1080x1920")); self.at(4, card)


class Cards(unittest.TestCase):
    def test_the_toolboxes_send_you_back_to_the_road(self):
        for n in ("legacy/guides/classic-pipeline.md", "references/creator-raw-motion-edit.md"):
            head = "\n".join((ROOT / n).read_text(encoding="utf-8").splitlines()[:14]); self.assertIn("start.py next", head, n); self.assertIn("steps.md", head, n)

    PARTS = ["**One job.**", "**Do**", "**Form**", "**Good.**", "**Bad, and why.**", "**Check**", "**Model.**"]

    def test_one_page_each_in_one_order(self):
        self.assertEqual(sorted(TEXT), sorted(CARDS))
        for n, t in TEXT.items():
            self.assertLessEqual(len(t.split()), 450, n); heads = re.findall(r"^\*\*(?:One job\.|Do|Form|Good\.|Bad, and why\.|Check|Model\.)\*\*", t, re.M); self.assertEqual(heads, self.PARTS, n)
            do, check = (re.search(rf"\*\*{k}\*\*(.*?)(?=^\*\*)", t, re.M | re.S)[1] for k in ("Do", "Check")); self.assertLessEqual(len(re.findall(r"^\d\. ", do, re.M)), 6, n); q = re.findall(r"^- (.+)", check, re.M); self.assertTrue(1 <= len(q) <= 6, n)
            for x in q: self.assertTrue(x.endswith("?"), (n, x))
            self.assertRegex(t.split("**Model.**")[1], r"(?i)^ (strong|small)", n)

    def test_the_brief_waits_for_the_answer_and_the_house_look_has_a_limit(self):
        self.assertIn("Then wait", TEXT["brief"]); self.assertIn("House look (products)", TEXT["shots"])

    def test_everything_named_exists(self):
        for f in set(re.findall(r"(?<![\w/])S/([\w./-]+\w)", STEPS)): self.assertTrue((ROOT / f).exists() or "node_modules" in f, f)      # that one comes with doctor --fix
        lib = "".join((ROOT / "film" / n).read_text(encoding="utf-8") for n in ("film.js", "parts.js", "grounds.js"))
        for f in ("cascade", "go", "anticipate", "arc", "WEIGHT"): self.assertRegex(STEPS, rf"`{f}\b|\.\.\.{f}\b"); self.assertRegex(lib, rf"export const {f}\b")
        self.assertNotRegex(STEPS, r"(?i)task 14|TODO|TBD|coming soon")

    def form(self, card): return re.search(r"\*\*Form\*\*.*?```\n(.*?)```", TEXT[card], re.S)[1]

    def test_the_brief_form_passes_once_filled_in(self):
        form = self.form("brief"); self.assertEqual(re.findall(r"^- (\w+):", form, re.M), [*list(step_check.BRIEF)[:8], "Budget", *list(step_check.BRIEF)[8:]])
        with tempfile.TemporaryDirectory() as t:
            fill = {**BRIEF, "Budget": "low"}; (Path(t) / "brief.md").write_text(re.sub(r"^- (\w+): .*", lambda m: f"- {m[1]}: {fill[m[1]]}", form, flags=re.M), encoding="utf-8"); self.assertEqual(step_check.check(t, "brief"), [])
            (Path(t) / "brief.md").write_text(form, encoding="utf-8"); self.assertEqual(len([e for e in step_check.check(t, "brief") if "not filled in" in e or "must be one of" in e or "Length" in e]), 15, step_check.check(t, "brief"))

    def test_the_prompt_and_visuals_forms_are_what_the_checker_reads(self):
        self.assertEqual(re.findall(r"^- ([A-Z][\w ]*):", self.form("prompt"), re.M), list(step_check.PROMPT)); self.assertEqual(re.findall(r"^- ([A-Z][\w ]*):", self.form("visuals"), re.M), [*step_check.CARD, *step_check.OPTIONS, *step_check.SHOW])
        with tempfile.TemporaryDirectory() as t:
            (Path(t) / "prompt.md").write_text(self.form("prompt"), encoding="utf-8"); self.assertEqual(len([e for e in step_check.check(t, "prompt") if "not filled in" in e]), 12)

    def test_the_story_form_passes_once_filled_in(self):
        with tempfile.TemporaryDirectory() as t:
            s = self.form("story"); n = iter(("object", "day", "machine")); s = re.sub(r"<kind>", lambda m: next(n), s); s = s.replace("<1, 2 or 3>", "2"); (Path(t) / "story.md").write_text(re.sub(r"<[^<>]+>", "a lamp on the counter", s), encoding="utf-8"); self.assertEqual(step_check.check(t, "story"), [])

    def test_the_shot_forms_have_every_field(self):
        for c in ("shots", "edit", "narration"):
            f = self.form(c); self.assertRegex(f, r"^### 0\.00-\d+\.\d\d · ", c); self.assertEqual([k for k in re.findall(r"^- (\w+):", f, re.M)], ["Says", *(["Cards"] if c != "edit" else []), "Means", "Frame", "Picture", "Moves", "Camera", "From"], c); self.assertRegex(f, r"(?m)^- \d\.\d\d b\d.*`\w+` .*sound: ", c)
        for x in (*spec_check.FRAMES, *spec_check.CAMERAS): self.assertIn(f"`{x}`", TEXT["shots"])

    def test_the_shot_forms_pass_the_strict_check_once_filled_in(self):
        """five shots made from the printed form, with nothing changed but the <...> and the times"""
        head = SPEC.format(size="1080x1920").split("### ")[0].replace("75 BPM (beat 0.8 s, b1 = 0.8)", "80 BPM (beat 0.75 s)")
        for c in ("shots", "edit", "narration"):
            form = self.form(c); step = float(re.match(r"### 0\.00-([\d.]+)", form)[1]); body = ""
            for i, (name, says, means, frame, cam, _, what) in enumerate(SHOTS):
                a = i * step; b = form.replace("0.00-" + f"{step:.2f}", f"{a:.2f}-{a + step:.2f}")
                for k, v in (("Says", says), ("Means", means), ("Frame", frame), ("Camera", cam + " 1.00 -> 1.06"), ("Picture", "the pill 640 -> 700 px wide at y 900, 260 px high")): b = re.sub(rf"(?m)^(- {k}: ).*", lambda m: m[1] + v, b)
                b = re.sub(r"<[^<>]+>", "the pill", b.replace("<name>", name)); hit = re.search(r"(?m)^- 0\.75 b1(.*)", b); b = b.replace(hit[0], "\n".join(f"- {a + .75 + 1.5 * j:g} b{(a + .75 + 1.5 * j) / .75:g}{hit[1]}" for j in range(int((step - .75) // 1.5) + 1))); body += b + "\n"
            s = head.replace("Length: 12 s", f"Length: {5 * step:g} s") + body; self.assertNotIn("<", s); self.assertEqual(spec_check.check(s, strict=True, script="\n".join(LINES))[0], [], c)
            if c != "edit": self.assertEqual([e for e in spec_check.check(s, strict=True, script="\n".join(LINES), exact=True)[0] if "same event" not in e], [], c)

    def test_the_sheet_form_is_what_the_checker_reads(self):
        f = self.form("sheet"); self.assertEqual(re.findall(r"^- (\w+):", f, re.M), list(spec_check.SHEET)); self.assertEqual(len([e for e in spec_check.sheet_check(f + "\n") if "not filled in" in e]), 6)

    def test_the_style_menu_and_the_picture_name_the_same_styles(self):
        menu = re.findall(r"^\| (\d+) \| \*\*(.+?)\*\* \|", (ROOT / "references/design-styles.md").read_text(encoding="utf-8"), re.M); drawn = re.findall(r"^  \['([^']+)', \(g\)", (ROOT / "film/styles/film.mjs").read_text(encoding="utf-8"), re.M)
        self.assertEqual([n for _, n in menu], drawn); self.assertEqual([int(i) for i, _ in menu], list(range(1, 13))); self.assertTrue((ROOT / "assets/styles.jpg").is_file())

    def test_the_story_card_names_every_kind(self):
        for k in step_check.KINDS: self.assertIn(f"`{k}`", TEXT["story"])

    def test_the_producer_asks_what_greenlight_asks(self):
        for gate, (_, questions) in gl.GATES.items():
            for q in questions: self.assertIn(q, TEXT["producer"], gate)

    def test_a_new_spec_holds_the_five_answers(self):
        with tempfile.TemporaryDirectory() as t:
            subprocess.run([sys.executable, str(ROOT / "film/start.py"), "new", t + "/f"], check=True, capture_output=True); s = (Path(t) / "f/spec.md").read_text(encoding="utf-8")
            for k in spec_check.FIELDS: self.assertRegex(s, rf"(?m)^- {k}: <")
            self.assertEqual(len([e for e in spec_check.check(s, strict=True, script="Go.")[0] if "missing or not filled in" in e]), 5); self.assertIn("## Sheet", s)


if __name__ == "__main__":
    unittest.main()
