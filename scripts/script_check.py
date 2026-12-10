"""script_check.py: is script.txt a natural, showable voice-over script? (references/script.md)
usage: python script_check.py script.txt [--lang en|hi] [--target SECONDS] [--tts tts.txt] [--report]
       python script_check.py --selfcheck
One sentence per line. FAIL: AI phrasing, a line > 22 words, a hook > 14 words or opening with a greeting, display/TTS
word counts that differ per line. WARN: > 1 number in a line, 3 long lines in a row, total length off the target by
> 20 %, narrating the picture ("as you can see"). --report (the user's own script): print everything, always exit 0.
"""
import re, sys
from pathlib import Path

BANNED = [r"\bdelve", r"\btapestry", r"testament to", r"in today'?s (?:fast[- ]paced )?world", r"\bunlock", r"\bunleash",
          r"game[- ]changer", r"revolutioni[sz]e|revolutionary", r"\bnot just\b.*\bit'?s\b", r"imagine a world", r"let'?s dive",
          r"buckle up", r"the rest is history", r"little did (?:he|she|they) know", r"changed everything forever",
          r"in this video", r"have you ever wondered",
          r"\b(?:next|now),? let'?s (?:look|talk|move|turn|see)", r"in (?:the|this) (?:next|following) (?:section|part|chapter)",
          r"\bin summary\b|\bto sum up\b|\bin conclusion\b"]  # announcing, not saying
GREETING = r"^(?:hi|hello|hey|welcome|namaste|assalam|salam)\b"
NARRATE = r"as you can see|here we have|on (?:the )?screen (?:now|you)"
FILLER = r"\b(?:simply|basically|actually|literally|truly|incredibly)\b"
NUMWORDS = r"\b(?:\d[\d,.]*|hundred|thousand|million|billion|trillion|percent|dozen)\b"
RATE = {"en": 3.0, "hi": 2.8}  # measured: Kokoro English 150 words in 48.5 s


def words(line):
    return [w for w in re.split(r"\s+", line.strip()) if re.search(r"\w", w)]


def check(lines, lang="en", target=None, tts=None):
    fails, warns = [], []
    for i, l in enumerate(lines, 1):
        n, low = len(words(l)), l.lower()
        for rx in BANNED:
            if re.search(rx, low):
                fails.append(f"L{i}: AI phrasing '{re.search(rx, low).group(0)}': say it the way a person would")
        if n > 22:
            fails.append(f"L{i}: {n} words (max 22): split it")
        if re.search(FILLER, low):
            warns.append(f"L{i}: filler word '{re.search(FILLER, low).group(0)}': cut it")
        if re.search(NARRATE, low):
            warns.append(f"L{i}: narrates the picture: let the picture show it")
        nums = len(re.findall(NUMWORDS, low))
        if nums > 2 or (nums == 2 and not re.search(r"\b(?:to|from|vs|versus|than|instead)\b", low)):
            warns.append(f"L{i}: several numbers in one line: one number per line, two only as a comparison")
    if lines:
        h = len(words(lines[0]))
        if h > 14:
            fails.append(f"L1 hook is {h} words (max 14): lead with the surprising fact")
        if re.search(GREETING, lines[0].strip().lower()):
            fails.append("L1 opens with a greeting: open on the hook")
    for i in range(len(lines) - 2):
        if all(len(words(lines[j])) > 16 for j in range(i, i + 3)):
            warns.append(f"L{i + 1}-L{i + 3}: three long lines in a row: add a short punch line")
    total = sum(len(words(l)) for l in lines) / RATE.get(lang, 2.5)
    if target and abs(total - target) > 0.2 * target:
        warns.append(f"about {total:.0f} s spoken, target {target:.0f} s: {'cut' if total > target else 'add'} lines")
    if tts is not None:
        if len(tts) != len(lines):
            fails.append(f"TTS file has {len(tts)} lines, display has {len(lines)}")
        for i, (a, b) in enumerate(zip(lines, tts), 1):
            if len(words(a)) != len(words(b)):
                fails.append(f"L{i}: display {len(words(a))} words vs TTS {len(words(b))}: word timing will drift")
    return fails, warns, round(total, 1)


def read(p):
    return [l.strip() for l in Path(p).read_text(encoding="utf-8").splitlines() if l.strip()]


def selfcheck():
    good = ["The first X-ray of a human body was a woman's hand.", "It was still wearing her wedding ring.",
            "In November eighteen ninety-five, a physicist was working in a dark lab."]
    f, w, t = check(good, target=10)
    assert not f and not w, (f, w)
    bad = ["Hello everyone, today we delve into the amazing and truly incredible story of how a tiny tube changed medicine",
           "It was not just a tube, it's revolutionary. Next, let's look at the lab.", "As you can see, in 1895 he paid 300 dollars for 2 tubes and 4 plates."]
    f, w, _ = check(bad, tts=["a b", "c"])
    j = " | ".join(f + w)
    for s in ("delve", "hook is", "greeting", "not just", "revolution", "next, let's look", "narrates", "filler word 'truly'", "several numbers", "TTS file has", "display 19 words"):
        assert s in j, (s, j)
    assert "about 2 s spoken" not in j
    print("selfcheck ok")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    if "--selfcheck" in sys.argv:
        selfcheck(); sys.exit()
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("script"); ap.add_argument("--lang", default="en"); ap.add_argument("--target", type=float)
    ap.add_argument("--tts"); ap.add_argument("--report", action="store_true")
    a = ap.parse_args()
    f, w, t = check(read(a.script), a.lang, a.target, read(a.tts) if a.tts else None)
    print(f"{len(read(a.script))} lines, about {t} s spoken")
    for x in w: print("WARN " + x)
    print(("NOTES (user's script, not rewritten)\n- " if a.report else "FAIL\n- ") + "\n- ".join(f) if f else "PASS")
    sys.exit(0 if a.report or not f else 1)
