#!/usr/bin/env python3
"""step_check.py: are the pages before the shots complete: brief.md, prompt.md, story.md, script.txt, visuals.md?

  python step_check.py <film> --step brief|prompt|story|script|score|visuals      exit 0 = PASS, 1 = something to write
  python step_check.py --selfcheck

brief: every field filled; one person as the viewer; the English voice only for English; the user's script keeps its words.
story: three `## Idea N · kind` of three kinds, each with its five fields; `- Chosen: N because ...`; every fact with two sources, or `- Facts: none`.
script: our own lines must pass script_check.py. The user's own words (Input: script, voice, footage) only get notes, but script.txt must be the text in
`Given`, word for word, unless `Given` ends with `words may change: "<what the user said>"`. Voice: none = words on screen, at most 7 in a line.
prompt: twelve lines, each marked [user], [real] or [guess]; no mood words; colours, a size and a time; every number of a long prompt from the user.
visuals: one card for each line of script.txt; an Event that changes something; a Prompt with a size, a hex and a time; words small, and neither neighbours nor the whole film with
words in one place; every mark, icon, screen and photo with its file (Real); one Showpiece in the film. NOTE only: the same camera or the same thing three times running.
"""
import argparse, re, sys, unicodedata
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import script_check, spec_check
INPUTS = ("topic", "prompt", "script", "voice", "footage", "sketch", "reference"); KINDS = ("object", "day", "machine", "inside", "place", "words", "person")
BRIEF = {"Input": " | ".join(INPUTS), "Given": '"<the user\'s own words, unchanged>"', "Mode": "ask | auto", "Viewer": "<one person>", "Problem": "<what goes wrong for them, one real moment>",
         "After": "<what they feel or do when it ends>", "Format": "1080x1920 | 1920x1080 | 1080x1080", "Length": "<seconds> s", "Voice": "am_liam | user | none", "Language": "<language>",
         "Look": '<the world in one line, or "choose from three">', "Real": "<links, screens, logos, photos, numbers with their source, or none>",
         "Keep": "<words or pictures that may not change, or none>", "Guessed": "<the fields above that the user did not say, or none>"}
IDEA = {"Person": "<who, in one moment>", "Pressure": "<what is at stake>", "Turn": "<what changes it>", "Last picture": "<what we see at the end>", "Only here": "<why it could not be about a competitor or another subject>"}
FIELDS = {*BRIEF, *IDEA, "Budget", "Chosen", "Facts"}; NONE_OK = ("Real", "Keep", "Guessed", "Voice", "Facts", "Words"); QUOTES = '"\u201c\u201d'
SIZE = r"\d\s?(?:%|px)"; SECOND = r"\d\s?s\b"; NUMBER = r"#[0-9a-f]{6}\b|\d+(?:[.,:]\d+)*"; QUOTED = r'["\u201c]([^"\u201c\u201d]+)["\u201d]'
CROWD = r"(?:(?:all|the|any|most|many|some|general|young|busy|other)\s+)*(?:every(?:one|body)|any(?:one|body)|people|users|customers|viewers|audience|public|folks|all)\b"
MARKS = "[\u061c\u200e\u200f\u202a-\u202e\u2066-\u2069]"        # invisible direction marks: Urdu text copied from a chat has them around its quotes

def read(path):
    try: return re.sub(MARKS, "", Path(path).read_text(encoding="utf-8-sig"))
    except FileNotFoundError: raise ValueError(f"{Path(path).name} is missing: write it first") from None
    except UnicodeDecodeError: raise ValueError(f"{Path(path).name} is not UTF-8 text: save it again as UTF-8") from None

def form(text):
    """`- Key: value` lines; a value runs on until the next key. The user's words and the facts may hold lines that look like keys: only our own keys end them"""
    out, key = {}, None
    for l in text.splitlines():
        m = re.match(r"- ([A-Z][\w ]*):\s*(.*)", l); free = key in ("Given", "Facts"); v = out[key].strip() if key else ""
        quoted = key == "Given" and v[:1] and v[0] in QUOTES and not (len(v) > 1 and v[-1] in QUOTES or sum(v.count(q) for q in QUOTES) % 2 == 0)
        if m and not quoted and (not free or m[1] in FIELDS): key = m[1]; out[key] = m[2]
        elif re.match(r"#+\s", l) and key != "Given": key = None
        elif key: out[key] += "\n" + l
    return {k: v.strip() for k, v in out.items()}
def read_form(path): return form(read(path))

def empty(key, value):
    """not filled in: nothing, `...`, TBD, or a <placeholder> left standing. The user's own words may hold <tags>, a link may stand in <https://...>"""
    v = value.strip(QUOTES + " .\u2026-"); return (not v or v.lower() in ("tbd", "todo", "?") or v.lower() in ("none", "n/a") and key not in NONE_OK
        or bool(re.fullmatch(r"<[^<>]*>", v) if key == "Given" else re.search(r"<(?!https?:)[^\W\d_][^<>\n]*>", v)))
def allowed(given):
    """did the user say that words may change? The form left as it is, or a no, is not a yes"""
    m = re.search(r"words may change:(.*)", given, re.I | re.S)
    return bool(m) and not empty("Given", m[1]) and not re.match(r"\W*(?:no(?!\W+(?:problem|worries|issue))|not|never|don.?t|nahin?|\u0646\u06c1\u06cc\u06ba)\b", m[1], re.I)
def first(value): return re.split(r"\n\s*\n", value)[0]        # free notes may stand below an empty line; they are not the field
def fields(f, need, where):
    return [f"{where}: `- {k}:` is {'missing' if k not in f else 'not filled in'}: write `- {k}: {need[k]}`" for k in need if k not in f or empty(k, f[k])]

def brief(d):
    f = read_form(d / "brief.md"); w = "brief.md"
    if any(k not in f and re.search(rf"^- {k}:", f.get("Given", ""), re.M) for k in BRIEF): return [f"{w}: `- Given:` never ends: put the closing quote \" after the user's last word, before the next field"], []
    err = fields(f, BRIEF, w); ok = {k: v for k, v in f.items() if not any(f"`- {k}:`" in e for e in err)}; low = lambda k: ok[k].lower()
    for k, choice in (("Input", INPUTS), ("Mode", ("ask", "auto")), ("Format", ("1080x1920", "1920x1080", "1080x1080")), ("Voice", ("am_liam", "user", "none"))):
        if k in ok and low(k) not in choice: err.append(f"{w}: `- {k}: {ok[k][:60]}` must be one of: {', '.join(choice)}")
    if f.get("Budget") and f["Budget"].lower() not in ("low", "normal"): err.append(f"{w}: `- Budget: {f['Budget'][:60]}` must be one of: low, normal")
    if "Length" in ok and not (re.fullmatch(r"\d+(\.\d+)? ?s", ok["Length"]) and float(ok["Length"].rstrip(" s"))): err.append(f"{w}: `- Length: {ok['Length'][:60]}` must be one number of seconds: `- Length: 15 s`")
    if "Viewer" in ok and re.match(CROWD, low("Viewer")): err.append(f"{w}: `- Viewer: {ok['Viewer'][:60]}` is a crowd: name one person, like `a shopkeeper who writes his accounts at night`")
    if ok.get("Voice", "").lower() == "am_liam" and "Language" in ok and not english(ok["Language"]): err.append(f"{w}: `- Voice: am_liam` only reads English; {ok['Language'][:40]} needs the user's voice or none: write `- Voice: user` or `- Voice: none`")
    if ok.get("Input", "").lower() == "script" and re.fullmatch(r"(?:none|nothing|no|n/a)\W*", ok.get("Keep", ""), re.I) and not allowed(ok.get("Given", "")):
        err.append(f"{w}: the user gave a script, so `- Keep: {ok['Keep']}` is wrong: write `- Keep: every word`. If the user allowed changes, end `- Given:` with: words may change: \"<what the user said>\"")
    return err, []
def english(language):
    w = set(re.findall(r"[^\W\d_]+", language.lower())); return bool(w & {"english", "en"}) and w <= {"english", "en", "us", "uk", "gb", "american", "british", "international", "simple", "plain"}

def ideas_in(text):
    """[(number, kind, its fields)] for every `## Idea N · kind`"""
    return [(m[1], m[2].strip(" `*").lower(), form(b)) for b in re.split(r"^## ", text, flags=re.M)[1:] if (m := re.match(r"Idea (\d+)\s*[·:.|\u2013\u2014-]+\s*(.+)", b))]
def chosen(text): return re.match(r"(?:idea\s*)?(\d+)\b[\s,.:·-]*because\b\s*(\S.*)", form(text).get("Chosen", ""), re.I | re.S)

def story(d):
    text = read(d / "story.md"); w = "story.md"; err = []; ideas = ideas_in(text); fmt = "`## Idea 1 · object`, `## Idea 2 · day`, `## Idea 3 · machine`"
    if len({n for n, _, _ in ideas}) != 3 or len(ideas) != 3: err.append(f"{w}: found {len(ideas)} of three ideas: write three headings: {fmt}")
    kinds = [k for _, k, _ in ideas]
    for n, k, f in ideas:
        if k not in KINDS: err.append(f"{w}: Idea {n}: `{k[:40]}` is not a kind: use one of {', '.join(KINDS)}")
        err += fields(f, IDEA, f"{w}: Idea {n}") + [f"{w}: Idea {n}: `- {x}:` has a loose line under it: write the field in one line. Why you like an idea goes only behind `- Chosen:`" for x in IDEA if re.search(r"\n(?=\S)", first(f.get(x, "")))]
    err += [f"{w}: two ideas of the kind `{k}`: give one of them another kind: {', '.join(x for x in KINDS if x not in kinds)}" for k in KINDS if kinds.count(k) > 1]
    f = form(text); c = chosen(text)
    if not c or empty("Chosen", c[2]): err.append(f"{w}: `- Chosen:` needs a number and a reason: write `- Chosen: 2 because <reason>`")
    elif c[1] not in [n for n, _, _ in ideas]: err.append(f"{w}: `- Chosen: {c[1]}` names no idea: choose one of {', '.join(n for n, _, _ in ideas) or 'the three'}")
    need = "write one line per fact, `  - <the fact> | <source 1> | <source 2>`, or `- Facts: none` when the film states no facts"; facts = f.get("Facts", "")
    if empty("Facts", facts): err.append(f"{w}: `- Facts:` is {'not filled in' if 'Facts' in f else 'missing'}: {need}")
    elif facts.lower().strip(" .") != "none":
        dot = r"(?:[-*\u2022]|\d+[.)]) "                                                      # with bullets an indented line goes on; without them every line is a fact
        for x in filter(str.strip, re.split(rf"\n\s*(?={dot})|\n(?=\S)" if re.search(rf"^\s*{dot}", facts, re.M) else "\n", facts)):
            what, *src = [p.strip() for p in re.sub(rf"^\s*{dot}", "", x).split("|")]; src = {s.lower() for s in src if not empty("", s)}
            if len(src) < 2 and not src & {"user", "the user"}: err.append(f"{w}: the fact \"{what[:60]}\" needs two sources: `  - {what[:60]} | <source 1> | <source 2>` (or `| user` when the user said it about their own thing)")
    return err, []

def tokens(line):
    """the words of a line, without case, punctuation and invisible direction marks; 2.5 %, it's and -5 stay whole"""
    s = "".join(c for c in unicodedata.normalize("NFC", line).replace("\u2019", "'").casefold() if unicodedata.category(c) != "Cf")
    return re.sub(r"\d[.,:/](?=\d)|\w['-](?=\w)|(?<!\S)-(?=\d)|[%\u066a&@#]|(.)", lambda m: " " if m[1] and unicodedata.category(m[1])[0] == "P" else m[0], s).split()
def said(given):
    """the user's text: between the first and the last quote when there are quotes; remarks stand behind them"""
    g = re.split(r"words may change:", given, flags=re.I)[0].strip(" ·\n"); return g[1:max(g.rfind(q) for q in QUOTES)] if g[:1] and g[0] in QUOTES and max(g.rfind(q) for q in QUOTES) else g
def changed(lines, given):
    a = [(t, n) for n, l in enumerate(lines, 1) for t in tokens(l)]; b = [t for l in said(given).splitlines() for t in tokens(l)]
    i = next((i for i, (x, y) in enumerate(zip(a, b)) if x[0] != y), min(len(a), len(b)))
    if i == len(a) == len(b): return []
    mine, his = " ".join(t for t, _ in a[i:i + 4]), " ".join(b[i:i + 4])
    what = f"L{a[i][1]}: \"{mine}\", but the user wrote \"{his}\" in `Given`" if i < min(len(a), len(b)) else f"L{a[i][1]}: \"{mine}\" is not in `Given`" if i < len(a) else f"it stops before \"{his}\" in `Given`"
    return [f"script.txt {what}: put the user's words back. `Given` needs one pair of quotes around the whole script, and any remark behind them. If the user allowed changes, end `Given` with: words may change: \"<what the user said>\""]

def script(d):
    if e := brief(d)[0]: return ["brief.md is not complete: run step_check.py <film> --step brief", *e], []
    f = read_form(d / "brief.md"); lines = [l.strip() for l in read(d / "script.txt").splitlines() if l.strip()]; kind, voice = f["Input"].lower(), f["Voice"].lower()
    if not lines: return ([], ["no words in this film"]) if kind == "footage" and voice == "none" else (["script.txt is empty: write one line per sentence" + (", at most 7 words" if voice == "none" else "")], [])
    fail, note, _ = script_check.check(lines, f["Language"][:2].lower(), None if voice == "none" else float(f["Length"].rstrip(" s")))
    err = [f"script.txt {x}" for x in fail]; note = [f"script.txt {x}" for x in note]
    if kind in ("script", "voice", "footage"): note = err + note; err = []                                                        # the user's words: tell, never rewrite
    if kind == "script" and not allowed(f["Given"]): err += changed(lines, f["Given"])
    if voice == "none": err += [f"script.txt L{n}: {len(script_check.words(l))} words on screen, at most 7 words: split it into two lines" for n, l in enumerate(lines, 1) if len(script_check.words(l)) > 7]
    return err, note

PROMPT = {"Viewer": "<one person, one moment, what goes wrong>", "Promise": "<what they can do afterwards>", "Only here": "<the one thing nobody else has>", "Arc": "<first picture> > <the turn> > <last picture>", "Look": "<the style, and what it becomes for this subject>",
          "World": "<the place, its surface, the light and its side>", "Colour": "<ground #…, surface #…, ink #…, accent #… and what it is for>", "Type": "<font, weight, size in %, how this film's words live and move>", "Motion": "<how things arrive and stop, in seconds>",
          "Sound": "<recorded things, music, BPM>", "Keep": "<their logo, words, pictures, or nothing>", "Never": "<the defaults you feel coming>"}
EXACT = {"Colour": (r"(?:#[0-9A-Fa-f]{6}\b.*?){3}", "three colours as hex, each with its job"), "Type": (SIZE, "a size, such as `3 % of the long side`"), "Motion": (SECOND, "a time, such as `lands in 0.36 s`")}
def moods(value): return sorted({m.lower() for m in re.findall(spec_check.MOOD, re.sub(QUOTED, "", value), re.I)})

def prompt(d):
    """the director's prompt: twelve exact lines, each with its mark; a long prompt from the user keeps its numbers"""
    text = read(d / "prompt.md"); f = form(text); w = "prompt.md"; bare = {k: re.sub(r"\s*\[\w+\]\W*$", "", v) for k, v in f.items()}; err, note = fields(bare, PROMPT, w), []
    for k in (k for k in PROMPT if k in f and not empty(k, bare[k])):
        mark = re.search(r"\[(user|real|guess)\]\W*$", f[k], re.I)
        if not mark: err.append(f"{w}: `- {k}:` has no mark: end the line with [user] (they said it), [real] (seen in a link or a file) or [guess] (you decided)")
        if k != "Never" and (m := moods(bare[k])):
            if mark and mark[1].lower() == "user": note.append(f"{w}: `- {k}:` the user said {', '.join(m)}: nobody can build that. Add behind their words what makes it so here")
            else: err.append(f"{w}: `- {k}:` says {', '.join(m)}: two designers would build two different things. Write what makes it so: a hex, a size, a second, an object")
        if k in EXACT and not re.search(EXACT[k][0], bare[k], re.S): err.append(f"{w}: `- {k}:` needs {EXACT[k][1]}")
    b = read_form(d / "brief.md") if (d / "brief.md").is_file() else {}
    if b.get("Input", "").lower() == "prompt":
        have = set(re.findall(NUMBER, (text + " ".join(v for k, v in b.items() if k != "Given")).lower())); lost = [x for x in dict.fromkeys(re.findall(NUMBER, re.sub(r"https?://\S+", "", said(b.get("Given", ""))).lower())) if x not in have]
        if lost: err.append(f"{w}: the user's prompt says {', '.join(lost[:8])}, and it is not here: their numbers win, carry every one over")
    return err, note

CARD = {"Sense": "<what it means under its words>", "See": "<the thing the camera sees>", "Event": "<start> -> <change> -> <end>", "Words": 'none, or "<words of the line>" · <where they live> · <size> % · <how they come, act and leave, in s>', "Tie": "<from the last card, to the next>",
        "Not": "<the first idea>", "Prompt": "<place; camera, angle; sizes %; light; material; #… for what; motion s; sound>", "Real": "<every mark, icon, screen, photo and face in the card: its file or address; or `built: <what it is made of>`>", "Mute": "pass, <why>", "Noun": "pass, <why>", "Neighbour": "pass, <why>"}
SHOW = {"Showpiece": "<what no hand could animate> · <what it proves>"}        # on one card of the film
BORROWED = r"\b(icons?|emojis?|logos?|avatars?|screenshots?|photos?|portraits?|glyphs?)\b"; STAND_IN = r"\b(placeholders?|lorem|dummy|stand-ins?|(?:generic|abstract|fake|made-up|invented)\s+(?:icons?|logos?|apps?|interface|ui|brands?|screens?))\b"        # a drawn sign for an idea is what looks cheap
OPTIONS = {"Option B": "<another thing and event>", "Option C": "<a third one>"}
def alike(a, b):
    """do two short descriptions say the same? More than half of the shorter one stands in the other"""
    a, b = (spec_check.gist(re.sub(r"[\d.]+\s?s?\b", "", x)) - {"word", "line", "come", "leav", "letter"} for x in (a, b)); return bool(a and b) and len(a & b) > .5 * min(len(a), len(b))
def visuals(d):
    """one card for each line of script.txt: something changes in it, somebody else could draw it, and words are not a headline"""
    lines = [l.strip() for l in read(d / "script.txt").splitlines() if l.strip()]; w = "visuals.md"
    if not lines: return [], []
    text = read(d / w); err, note, cards = [], [], {}
    for b in re.split(r"^## ", text, flags=re.M)[1:]:
        if not (m := re.match(r"S(\d+)\b\W*(.*)", b)): continue
        if int(m[1]) in cards: err.append(f"{w}: two cards are called S{m[1]}: keep the better one, its rival goes under `- Option B:`")
        cards[int(m[1])] = (m[2], form(b))
    for n in sorted(set(cards) - set(range(1, len(lines) + 1))): err.append(f"{w}: S{n} belongs to no line: script.txt has {len(lines)} lines")
    thrifty = (d / "brief.md").is_file() and read_form(d / "brief.md").get("Budget", "").lower() == "low"      # one idea for each card
    shown = {}      # card -> (where its words live, how they move)
    for n, l in enumerate(lines, 1):
        if n not in cards: err.append(f"{w}: line {n} of script.txt has no card: write `## S{n} · \"{l}\"`"); continue
        head, f = cards[n]; s = f"{w}: S{n}"; err += fields(f, CARD if thrifty or 1 < n < len(lines) and not OPTIONS.keys() & f.keys() else {**CARD, **OPTIONS}, s); ok = {k: v for k, v in f.items() if not empty(k, v)}
        if tokens(head) != tokens(l): err.append(f"{s}: the heading says {head[:50]}, line {n} of script.txt says \"{l[:50]}\": copy the line word for word")
        for k in ok:
            if k != "Not" and (m := moods(ok[k])): err.append(f"{s}: `- {k}:` says {', '.join(m)}: nobody can draw that. Write a size, a colour or an object")
        if e := ok.get("Event"):
            steps = [x for x in re.split(r"\s*(?:->|→|>)\s*", e) if x]
            if v := re.search(spec_check.VAGUE, e, re.I): err.append(f"{s}: Event says \"{v[0]}\", and that changes nothing: what is different at the end? `<start> -> <change> -> <end>`")
            elif len(steps) < 3 or any(spec_check.gist(a) == spec_check.gist(b) for a, b in zip(steps, steps[1:])): err.append(f"{s}: Event has no change: write three different states, `<start> -> <change> -> <end>`")
        if p := ok.get("Prompt"):
            if miss := [name for rule, name in ((SIZE, "a size (`38 % of the width`)"), (r"#[0-9A-Fa-f]{6}\b", "a colour as hex"), (SECOND, "a time (`0.4 s`)")) if not re.search(rule, p)]: err.append(f"{s}: Prompt has no {', no '.join(miss)}: two people would draw two pictures")
        seen = re.sub(r"\b(?:no|not|without|never)\s[^,;.]*", "", " ; ".join(ok.get(k, "") for k in ("See", "Event", "Prompt", "Showpiece")), flags=re.I)
        if m := re.search(STAND_IN, seen, re.I): err.append(f"{s}: \"{m[0]}\" is a stand-in: show the real thing, build it as an object, or leave it out")
        if "Real" in ok and (m := re.search(BORROWED, seen, re.I)) and not re.search(r"https?://|[\w-]+\.(?:svg|png|jpe?g|webp|html?|mp4|mov|js)\b", ok["Real"]): err.append(f"{s}: the picture has \"{m[0]}\" and `- Real:` names no file or address for it: fetch the true one (S/scripts/logo.py, the user's files), or tell it without")
        for k in ("Mute", "Noun", "Neighbour"):
            if k in ok and not re.match(r"\W*pass\b.*\w{3}", ok[k], re.I | re.S): err.append(f"{s}: `- {k}:` must say `pass, <why>`. It does not pass? Then make the card again")
        if (t := ok.get("Words")) and not re.match(r"none\b", t, re.I):
            quoted, *rest = re.split(r"\s+·\s+", t); size = re.search(r"([\d.]+)\s?%", rest[1]) if len(rest) > 1 else None
            if len(rest) < 3 or not re.search(QUOTED, quoted) or not size or not re.search(SECOND, rest[2]): err.append(f"{s}: write `- Words: none`, or all four parts: {CARD['Words'].removeprefix('none, or ')}"); continue
            if new := [x for q in re.findall(QUOTED, quoted) for x in tokens(q) if x not in tokens(l)]: err.append(f"{s}: Words shows {', '.join(new)}, which is not in the line. Text of an interface belongs to Prompt")
            if float(size[1]) < 2.2: err.append(f"{s}: words of {size[1]} % cannot be read on a phone: 2.2 % of the long side or more")
            shown[n] = (rest[0], rest[2], float(size[1]))
    for a, b in ((n - 1, n) for n in shown if n - 1 in shown):
        if alike(shown[a][0], shown[b][0]): err.append(f"{w}: the words of S{a} and S{b} stand in the same place ({shown[b][0][:40]}): give S{b} another one, or `none`")
        if alike(shown[a][1], shown[b][1]): err.append(f"{w}: the words of S{a} and S{b} move the same way ({shown[b][1][:40]}): what does the meaning of S{b} do to its words?")
    if len(top := [n for n, x in shown.items() if re.search(r"\b(top|upper|headline)\b", x[0], re.I)]) > 1: err.append(f"{w}: words at the top in S{', S'.join(map(str, top))}: a headline over every picture is a slide. Once at most")
    if len(big := [n for n, x in shown.items() if x[2] > 4.5]) > 1: err.append(f"{w}: big words in S{', S'.join(map(str, big))}: one big type moment in a film, the others 2.2-4.5 %")
    if len(lines) > 3 and len(shown) == len(lines):
        b = read_form(d / "brief.md") if (d / "brief.md").is_file() else {}; asked = b.get("Voice", "").lower() == "none" and "every word" in b.get("Keep", "").lower()
        (note if asked else err).append(f"{w}: every card shows words. Which picture says its line alone? Write `- Words: none` there")
    if not thrifty and len(lines) > 2 and len(cards) >= len(lines) and not any(all(k in cards[n][1] for k in OPTIONS) for n in range(2, len(lines)) if n in cards): err.append(f"{w}: no card between the first and the last has `- Option B:` and `- Option C:`: find the turn of the film and give it two more ideas")
    show = [n for n, c in cards.items() if "Showpiece" in c[1] and not empty("Showpiece", c[1]["Showpiece"])]
    if len(lines) > 2 and len(cards) >= len(lines) and not show: err.append(f"{w}: no card has `- Showpiece:`: which picture will make people stop and ask how it was made? S/references/motion-craft.md, part 8")
    if len(show) > 1: note.append(f"{w}: a Showpiece in S{', S'.join(map(str, show))}: can you finish more than one? A half-made one is worse than none")
    look = {n: (m[0].lower() if (m := re.search(rf"\b({'|'.join(spec_check.CAMERAS)}|holds?)(?=(?:es|s)?\b)", c[1].get("Prompt", ""), re.I)) else "", c[1].get("See", "")) for n, c in cards.items()}
    for n in sorted(look):
        if n + 2 in look and n + 1 in look:
            a, b, c = look[n], look[n + 1], look[n + 2]
            if a[0] and a[0] == b[0] == c[0]: note.append(f"{w}: the camera does `{a[0]}` in S{n}, S{n + 1} and S{n + 2}. Would another one say it better?")
            if alike(a[1], b[1]) and alike(b[1], c[1]): note.append(f"{w}: S{n}, S{n + 1} and S{n + 2} look at the same thing. Change the distance or the side")
    return err, note

def score(d):
    """the rhythm of a measured film, filled with the things of this one"""
    import score as sc
    if not (d / "score.md").is_file(): return ["score.md is missing: python S/scripts/score.py pick <film>, then take. The user sent a video? take <film> <their video>"], []
    return sc.open_rows(d), []

STEPS = {"brief": brief, "prompt": prompt, "story": story, "script": script, "score": score, "visuals": visuals}
def look(folder, step):
    """(what must be written, notes)"""
    try: return STEPS[step](Path(folder))
    except ValueError as e: return [str(e)], []
def check(folder, step): return look(folder, step)[0]

def selfcheck():
    import tempfile
    with tempfile.TemporaryDirectory() as d:
        put = lambda n, t: (Path(d) / n).write_text(t, encoding="utf-8")
        good = {"Input": "script", "Given": '"The watch stopped. He ran."', "Mode": "ask", "Viewer": "a student", "Problem": "it stopped", "After": "he smiles", "Format": "1080x1920", "Length": "3 s", "Voice": "am_liam", "Language": "English", "Look": "a bench", "Real": "none", "Keep": "every word", "Guessed": "none"}
        page = lambda **o: "".join(f"- {k}: {v}\n" for k, v in {**good, **o}.items())
        put("brief.md", page()); put("script.txt", "The watch stopped.\nHe ran.\n"); assert not check(d, "brief") and not check(d, "script"), check(d, "script")
        put("script.txt", "The watch stopped.\nHe walked.\n"); assert "L2" in check(d, "script")[0]
        for k, v, want in (("Viewer", "everyone", "one person"), ("Keep", "none", "every word"), ("Language", "Urdu", "user's voice or none"), ("Look", "<the world>", "not filled in")): put("brief.md", page(**{k: v})); assert want in check(d, "brief")[0], (k, check(d, "brief"))
        put("story.md", "".join(f"## Idea {n} · {k}\n" + "".join(f"- {x}: a dot\n" for x in IDEA) for n, k in enumerate(KINDS[:3], 1)) + "- Chosen: 1 because it is round\n- Facts: none\n"); assert not check(d, "story"), check(d, "story")
        put("story.md", "## Idea 1 · day\n## Idea 2 · day\n"); e = " | ".join(check(d, "story")); assert all(w in e for w in ("three ideas", "two ideas of the kind", "Only here", "Chosen", "Facts")), e
        card = lambda n, l, **o: f'## S{n} · "{l}"\n' + "".join(f"- {k}: {v}\n" for k, v in {"Sense": "it is late", "See": "a dial", "Event": "it runs -> the hand sticks -> it stands", "Words": "none", "Tie": "to the next", "Not": "a clock", "Prompt": "dial 60 % wide, #FFFFFF, stops in 0.3 s", "Mute": "pass, it stops", "Noun": "pass, no clock", "Real": "none", "Neighbour": "pass, it is near", "Option B": "a bus", "Option C": "a door", **o}.items())
        put("script.txt", "The watch stopped.\nHe ran.\n"); put("visuals.md", card(1, "The watch stopped.") + card(2, "He ran.")); assert not check(d, "visuals"), check(d, "visuals")
        put("visuals.md", card(1, "The watch stopped.", Event="the dial moves a little") + card(2, "He ran.", Prompt="a dial")); e = " | ".join(check(d, "visuals")); assert "a little" in e and "no colour" not in e and "a colour as hex" in e, e
    print("PASS step_check.py selfcheck")

if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); a.add_argument("film", nargs="?"); a.add_argument("--step", choices=STEPS); a.add_argument("--selfcheck", action="store_true"); a = a.parse_args()
    if a.selfcheck: selfcheck(); sys.exit()
    if not a.film or not a.step: sys.exit(__doc__)
    e, w = look(a.film, a.step)
    for x in e: print("FAIL", x)
    for x in w: print("note", x)
    print("FAIL" if e else "PASS", f"{len(e)} to fix"); sys.exit(bool(e))
