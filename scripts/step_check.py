#!/usr/bin/env python3
"""step_check.py: are the first three pages of a film complete: brief.md, story.md, script.txt?

  python step_check.py <film> --step brief|story|script      exit 0 = PASS, 1 = something to write
  python step_check.py --selfcheck

brief: every field filled; one person as the viewer; the English voice only for English; the user's script keeps its words.
story: three `## Idea N · kind` of three kinds, each with its five fields; `- Chosen: N because ...`; every fact with two sources, or `- Facts: none`.
script: our own lines must pass script_check.py. The user's own words (Input: script, voice, footage) only get notes, but script.txt must be the text in
`Given`, word for word, unless `Given` ends with `words may change: "<what the user said>"`. Voice: none = words on screen, at most 7 in a line.
"""
import argparse, re, sys, unicodedata
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import script_check
INPUTS = ("topic", "prompt", "script", "voice", "footage", "sketch", "reference"); KINDS = ("object", "day", "machine", "inside", "place", "words", "person")
BRIEF = {"Input": " | ".join(INPUTS), "Given": '"<the user\'s own words, unchanged>"', "Mode": "ask | auto", "Viewer": "<one person>", "Problem": "<what goes wrong for them, one real moment>",
         "After": "<what they feel or do when it ends>", "Format": "1080x1920 | 1920x1080 | 1080x1080", "Length": "<seconds> s", "Voice": "am_liam | user | none", "Language": "<language>",
         "Look": '<the world in one line, or "choose from three">', "Real": "<links, screens, logos, photos, numbers with their source, or none>",
         "Keep": "<words or pictures that may not change, or none>", "Guessed": "<the fields above that the user did not say, or none>"}
IDEA = {"Person": "<who, in one moment>", "Pressure": "<what is at stake>", "Turn": "<what changes it>", "Last picture": "<what we see at the end>", "Only here": "<why it could not be about a competitor or another subject>"}
FIELDS = {*BRIEF, *IDEA, "Chosen", "Facts"}; NONE_OK = ("Real", "Keep", "Guessed", "Voice", "Facts"); QUOTES = '"\u201c\u201d'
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
        elif l.startswith("#") and key != "Given": key = None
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

STEPS = {"brief": brief, "story": story, "script": script}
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
