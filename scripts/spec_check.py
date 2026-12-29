#!/usr/bin/env python3
"""spec_check.py: is this film spec exact enough to build from? (format: references/film-spec.md)

  python spec_check.py spec.md [--cues cues.json] [--strict [auto]]      exit 0 = PASS
  python spec_check.py --selfcheck

FAIL: a missing header line, a gap or overlap between shots, a shot with neither `From:` nor `Cut:`, a shot the thread is not in (unless a
`Cut:` line says what carries across), no event for longer than two beats (or 1.5 s), fewer than two thirds of the events on the beat grid, an event with no curve or cause, a Picture with
fewer than three measures, mood words instead of measures, a fade. With --cues: an event that names a sound but has no cue near it.
With --strict (`auto`: only when brief.md is beside the spec) also: a line of script.txt that no shot says, `Says` with words the script does not have, a shot without `Says`, `Means`, `Frame`, `Moves` or `Camera`,
a meaning that repeats the sentence, a move with no lead or follower. With a visuals.md beside the spec: a shot without `Cards: S2, S3`, a card that no shot shows.
And, for a film with a `## Sheet` or one whose shots were not approved before the sheet existed (not for an edit of real footage): a sheet line that is missing or has no measures,
a Picture in which nothing changes size or place (`620 -> 940 px`), a Camera without its two values (`push 1.00 -> 1.08`), an event that does not say what caused it (`by: the tap`), says
only that something moves "a little", or says the same as an earlier one.
NOTE only, because taste is advice and never stops a film: one kind of frame twice running or over 35 % of the film, one camera move three times running, a rest that does not say what keeps moving, no `World:` or `Pace:` line, few shots with no reason given. `Thread:` and the older `Hero:` mean the same.
"""
import argparse, json, re, sys, unicodedata
from pathlib import Path
HEAD = ("Length", "Story", "Thread", "Grid", "Look", "Never")
MOOD = r"\b(premium|beautiful|stunning|cinematic|dynamic|modern|sleek|elegant|amazing|eye-catching|professional|high[- ]quality|smooth(?:ly)?|nice(?:ly)?|cool)\b"
MOTION = r"`[a-z]+`|\bspring\b|\bgravity\b|\bquintic\b|\blinear\b|\bbezier\b|\bwheel\b|\bcut\b|\bwith the\b|\bin time with\b"
FRAMES = ("macro", "full-bleed", "off-centre", "top-down", "split", "grid-of-many", "small-in-wide", "through", "path", "in-hand", "type-only", "headline-over-object")
CAMERAS = ("punch", "crash", "whip", "glide", "push", "follow", "still")
FIELDS = {"Says": "the script lines this shot shows, word for word, or `none`", "Means": "what the viewer should understand, not the sentence again", "Frame": "one of " + ", ".join(FRAMES),
          "Moves": "`lead the pen writes (0.36 s) -> follow its shadow 3 f later -> rest while the camera pushes on`", "Camera": "one of " + ", ".join(CAMERAS)}
SHEET = {"Style": "its name in the style menu of references/design-styles.md, or the user's own words", "Build": "the thread as an object: outline, sizes, lit colour, shadow colour, what it does when it is hit",
         "Light": "where it comes from, how long and how soft the shadows are, what glows", "Layers": "far, middle and near: what is in each and how fast it goes, such as `far glow 0.3 · middle card 1 · near petals 1.6`",
         "Motion": "how things arrive, land and leave, in seconds, Hz or %", "Sound": "the family of recordings, and what is never heard"}
CHANGE = r"\d[\d.,]*\s?(?:[a-z%°]+\s?)?(?:->|→)\s?-?\d"      # 620 -> 940 px, 620 px -> 940 px, 1.00 → 1.08
VAGUE = r"\b(a little|a bit|slightly|somewhat|somehow|moves? around|animates?|comes? alive)\b"
VALUE = r"(.*(?:\n(?!- |#|[^\S\n]*$).+)*)"      # a value may run on to the next lines
KEYS = "|".join((*HEAD, "Hero", "World", "Pace", "From", "Cut", "Picture", "Cards", *FIELDS, *SHEET))
UNFILLED = r"<[^<>]+>|\btbd\b|^\W*(?:none|n/?a|todo)?\W*$"
LETTERS = str.maketrans("يىكهةۀۂ", "ییکہہہہ")      # the same Urdu letter from an Arabic keyboard
STOP = set("""a an the and or but so if of to in on at by for from with as is are was were be been am do does did has have had will would can could not no it its he she they we you i his her their our your my
him them us me this that these those there here now then than when while who what how very just too also up out into over every all
ka ki ke ko se ne mein main hai hain tha thi aur par ye yeh wo woh bhi kar raha rahi rahe jo ek apna apne apni us is ho gaya gayi chuki chuka hua hui
کا کی کے کو سے نے میں ہے ہیں تھا تھی تھے اور پر یہ وہ بھی کر رہا رہی رہے جو ایک اپنا اپنے اپنی اس ان ہو گیا گئی گئے چکی چکا چکے ہوا ہوئی ہوئے اب نہیں تو""".split())

def read(path):
    """a text file, UTF-8 or UTF-16 with its byte order mark; a ValueError says in one sentence why it cannot be read"""
    p = Path(path)
    try:
        with p.open("rb") as f: bom = f.read(2)
        return p.read_text(encoding="utf-16" if bom in (b"\xff\xfe", b"\xfe\xff") else "utf-8-sig")
    except UnicodeError: raise ValueError(f"{p} is not UTF-8 text: save it again as UTF-8") from None
    except OSError as e: raise ValueError(f"{p} is a folder: give the file in it, such as spec.md" if p.is_dir() else f"{p} is missing: check the path" if isinstance(e, FileNotFoundError) else f"{p} cannot be opened: {e.strerror}") from None

def words(s):
    s = re.sub("['’‘ʼ`]|[\u0610-\u061a\u0640\u064b-\u065f\u0670\u06d6-\u06ed]", "", unicodedata.normalize("NFKC", s).casefold().translate(LETTERS)); k = [(c, unicodedata.category(c)) for c in s]
    return "".join("" if g == "Cf" else c if g[0] in "LMN" else " " for c, g in k).split()
def gist(s):
    s = re.sub(r"\b([A-Z]\w*) (?=[A-Z])", r"\1", s)      # Ali Khan is one name, not two shared words
    return {re.sub("(ing|ed|es|s|e)$", "", w) if w.isascii() and len(w) > 4 else w for w in words(s) if w not in STOP}
def in_order(lines, said):
    """the lines that `said` holds whole and in the script's order (the heaviest such chain), and those it holds in another place"""
    best, spots = [(0, 0, ())], []
    for i, l in enumerate(lines):
        here = [(i, k) for k, w in enumerate(said) if w == l[0] and said[k:k + len(l)] == l]; spots += here
        prev = [max((b for b in best if b[1] <= at), key=lambda b: b[0]) for _, at in here]      # chosen before this line joins `best`: said twice, it counts once
        best += [(weight + len(l), at + len(l), (*c, (i, at))) for (weight, _, c), (_, at) in zip(prev, here)]
    chain = max(best)[2]; taken = {k for i, at in chain for k in range(at, at + len(lines[i]))}
    return {i for i, _ in chain}, {i for i, at in spots if taken.isdisjoint(range(at, at + len(lines[i])))}

def approved(folder):
    """did the shots of this film ever get a yes?"""
    try: said = json.loads((Path(folder) / "gates.json").read_text(encoding="utf-8")).get("shots", [])
    except (OSError, ValueError, AttributeError): return False
    return any(v.get("verdict") == "pass" for v in said if isinstance(v, dict))
def cards_in(folder):
    """the numbers of the cards in visuals.md, or None when the film has none"""
    f = Path(folder) / "visuals.md"; return {int(n) for n in re.findall(r"^## S(\d+)\b", read(f), re.M)} if f.is_file() else None
def exact(folder, text):
    """must this spec have the sheet and the exact shots? Not an edit of real footage, and not a film whose shots had their yes before the sheet existed"""
    if re.search(r"^## Sheet\b", text, re.M | re.I): return True
    d = Path(folder); b = d / "brief.md"
    if b.is_file() and re.search(r"^- Input:\s*footage\b", read(b), re.M | re.I): return False
    return not approved(d)
def sheet_check(text):
    """`## Sheet`: how the film is built, written before any shot"""
    err = []; m = re.search(r"^## Sheet\b[^\n]*\n(.*?)(?=^#{2,3} |\Z)", text, re.M | re.S | re.I)
    if not m: err.append("no `## Sheet`: before any shot, write how the film is built: " + ", ".join(f"`- {k}:`" for k in SHEET))
    else:
        f = {k: " ".join(v[0].split()) if (v := re.findall(rf"^- {k}:{VALUE}", m[1], re.M)) else "" for k in SHEET}; hexes = len(set(re.findall(r"#[0-9A-Fa-f]{6}", f["Build"]))); count = lambda k: len(re.findall(r"(?<![#\w.])\d[\d.]*", re.sub(r"#[0-9A-Fa-f]{6}", "", f[k])))
        for k, how in SHEET.items():
            if not f[k] or re.search(UNFILLED, f[k], re.I): err.append(f"sheet: `- {k}:` is missing or not filled in. Write {how}"); f[k] = None
        if f["Build"] and (hexes < 2 or count("Build") < 3): err.append(f"sheet: Build has {count('Build')} sizes and {hexes} colours: at least 3 sizes and 2 colours (lit side, shadow side), so that two people would draw the same object")
        if f["Light"] and not count("Light"): err.append("sheet: Light has no number: say from where (o'clock or degrees) and how long the shadow is")
        if f["Layers"] and count("Layers") < 3: err.append("sheet: Layers needs three speeds, such as `far glow 0.3 · middle card 1 · near petals 1.6`")
        if f["Motion"] and count("Motion") < 3: err.append("sheet: Motion needs three numbers: how long things take to arrive, to land and to leave")
    return err
def exact_check(text, shots):
    """the sheet above the shots, and what every shot must say in numbers"""
    err, told = sheet_check(text), {}
    for name, _, _, s in shots:
        pic = re.search(rf"^- Picture:{VALUE}", s, re.M); cam = re.search(rf"^- Camera:{VALUE}", s, re.M)
        if pic and not re.search(CHANGE, pic[1]): err.append(f"{name}: nothing in Picture changes: give the thread its size or place at the start and at the end, like `the card 620 -> 940 px wide`")
        if cam and cam[1].strip() and not re.match(r"\W*still\b", cam[1], re.I) and not re.search(CHANGE, cam[1]): err.append(f"{name}: Camera has no start and end: write `push 1.00 -> 1.08`, or `glide x 540 -> 760`")
        for t, l in re.findall(r"^- ([\d.]+) (.+)$", s, re.M):
            what = re.sub(r"^b[\d.]+\s*", "", l.split(" · ")[0]).strip()
            if not (by := re.search(r"\bby:\s*([^·\n]+)", l)) or re.search(UNFILLED, by[1], re.I): err.append(f"{name}: {t} does not say what caused it: add `by: the tap` (or the word, the hit, the weight)")
            if v := re.search(VAGUE, what, re.I): err.append(f'{name}: {t} says "{v[0]}": say what changes, from what to what')
            key = frozenset(gist(what))
            if key and key in told: err.append(f'{name}: {t} is the same event as at {told[key]} ("{what[:50]}"): what is new for the viewer here?')
            told.setdefault(key, t)
    return err

def strict_check(shots, length, pace, script):
    """shots: [(name, start, end, block)]"""
    err, note, F, said, time = [], [], [], [], {}
    for name, a, b, s in shots:
        f = {}
        for k, how in FIELDS.items():
            v = re.findall(rf"^- {k}:{VALUE}", s, re.M); f[k] = " ".join(" ".join(v).split())
            if len(v) > 1 and k != "Says": f[k] = ""; err.append(f"{name}: `- {k}:` is written {len(v)} times. Keep one")
            elif not f[k] or (f[k].startswith("<") if k == "Says" else re.search(UNFILLED, f[k], re.I)): f[k] = ""; err.append(f"{name}: `- {k}:` is missing or not filled in. Write {how}")
        if re.fullmatch(r"(none|-|—)\.?( *\(.*\))?", f["Says"], re.I): f["Says"] = ""
        said += words(f["Says"]); m, y = gist(f["Means"]), gist(f["Says"]); both = len(m & y)
        if m and (words(f["Means"]) == words(f["Says"]) or both > 1 and both > .6 * len(m)): err.append(f'{name}: Means "{f["Means"]}" says the sentence again; what should the viewer understand? Such as "his day ends hours after the shop does"')
        for k, names in (("Frame", FRAMES), ("Camera", CAMERAS)):
            w = re.match(r"`?([\w-]+)", f[k]); w = w[1].lower() if w else ""
            if f[k] and w not in names: err.append(f'{name}: {k} "{f[k]}" is not a name we know. Start it with {FIELDS[k]}' + (". A dive joins two shots: write it in `From:`" if w == "dive" else "")); w = ""
            f[k] = w
        kind, cam = f["Frame"], f["Camera"]
        if kind and F and F[-1]["Frame"] == kind: note.append(f"{name}: the same Frame ({kind}) as the shot before it ({F[-1]['name']}). Give one of them another kind")
        if kind == "headline-over-object" and kind in time: note.append(f"{name}: a second headline-over-object; once per film is usually enough")
        if kind: time[kind] = time.get(kind, 0) + b - a
        if cam and len(F) > 1 and F[-1]["Camera"] == F[-2]["Camera"] == cam: note.append(f"{name}: the camera does `{cam}` three times running. Would another move say it better?")
        part = {k: [p for p in re.split(r"->|→|;|,\s*(?=(?:lead|follow|rest)\b)", f["Moves"], flags=re.I) if re.match(rf"\W*{k}(s|ers?)?\b\W+\w", p, re.I)] for k in ("lead", "follow", "rest")}
        if f["Moves"]:
            for k, how in (("lead", "lead the pen writes a line (0.36 s)"), ("follow", "follow the lamp dims 5 f later")):
                if not part[k]: err.append(f"{name}: Moves has no `{k}`. Write `{how}`; put `->` between the parts")
            if part["rest"] and not re.search(r"\bwhile\s+\w", " ".join(part["rest"]), re.I) and not re.match("`?calm", pace, re.I): note.append(f"{name}: what keeps moving while it rests? Write `rest while the camera pushes on`; a picture that stands still loses the viewer")
        F.append({**f, "name": name})
    for kind, t in time.items():
        if len(shots) > 2 and t > .35 * length + .011: note.append(f"Frame {kind} fills {t / length * 100:.0f} % of the film; over 35 % it starts to look like one picture. Would another kind help one of its shots?")      # two shots cannot stay under 35 %
    if script is None: return err + ["there is no script.txt beside the spec. Write one sentence per line: what the voice says, or the words on screen. A film with no words at all: make an empty script.txt"], note
    lines = [l.strip("\ufeff ") for l in script.splitlines() if words(l)]; old = set(said) - set(words(script)); good, seen = in_order([words(l) for l in lines], said)
    for i, l in enumerate(lines):
        if i not in good: err.append(f'script line {i + 1}: "{l}" ' + ("is in `Says:`, but out of order. Put the shots in the order of script.txt" if i in seen else "is in no `Says:`. Copy it word for word into the shot that shows it"))
    if len(good) == len(lines):      # else the missing line above is the message
        for f in F:
            if old & set(words(f["Says"])): err.append(f'{f["name"]}: Says "{f["Says"]}" has words that are not in script.txt: {", ".join(w for w in words(f["Says"]) if w in old)}. Copy the line from script.txt, or write `none` if it was taken out')
    return err, note

def check(text, cues=None, strict=False, script=None, exact=False, cards=None):
    text = re.sub(rf"^- ({KEYS}):", lambda m: f"- {m[1].capitalize()}:", text, flags=re.M | re.I)      # `- says:` is `- Says:`
    blocks = re.split(r"^### ", text, flags=re.M)[1:]; text = re.sub(rf"^- (Says|Means):{VALUE}\n?", "", text, flags=re.M)      # the script's own words are not the builder's: no mood words there, and saying the thread is not showing it
    err, warn = [], []; shown = []; head = {m[1]: m[2] for m in re.finditer(r"^- (\w+): (.+)$", text.split("\n## ")[0], re.M)}
    if "Hero" in head: head.setdefault("Thread", head["Hero"])
    for k in HEAD:
        if k not in head: err.append(f"header: `- {k}:` is missing")
    if err: return err, warn
    L = re.search(r"([\d.]+) s", head["Length"]); L = float(L[1]) if L else 0; B = re.search(r"([\d.]+) BPM", head["Grid"]); beat = 60 / float(B[1]) if B else 0
    if not L or not re.search(r"\d{3,4}x\d{3,4}", head["Length"]) or "fps" not in head["Length"]: err.append("Length needs seconds, WxH and fps")
    if not beat: err.append("Grid needs a tempo: `80 BPM (beat 0.75 s, …)`")
    if len(set(re.findall(r"#[0-9A-Fa-f]{6}", head["Look"]))) < 3: err.append("Look needs at least 3 hex colours, each with its job")
    hero = re.match(r"([\w' -]+)", head["Thread"]); hero = hero[1].strip().lower() if hero else ""
    if not hero: err.append("Thread starts with its short name: `tea (the drop, the dial, the cup)`")
    shots = re.split(r"^### ", text, flags=re.M)[1:]; prev = 0.; events = []
    if not shots: err.append("no shots: `### 0.00-1.50 · Name`")
    for n, s in enumerate(shots):
        m = re.match(r"([\d.]+)-([\d.]+) · (.+)", s)
        if not m: err.append(f"shot {n + 1}: the heading must read `### 0.00-1.50 · Name`"); continue
        a, b, name = float(m[1]), float(m[2]), m[3].strip()
        if abs(a - prev) > .011: err.append(f"{name}: starts at {a} but the last shot ended at {prev}")
        shown.append((name, a, b, blocks[n])); prev = b; frm = re.search(r"^- From: (.+)$", s, re.M); pic = re.search(r"^- Picture: (.+)$", s, re.M)
        cut = re.search(r"^- Cut: (.+)$", s, re.M)
        if n and not frm and not cut: err.append(f"{name}: no `- From:` (what in the last shot does this one grow out of?) and no `- Cut:` (what carries across it: a sound, a colour, a word, a direction?)")
        if hero not in s.lower() and not cut: err.append(f"{name}: the thread ({hero}) is not in it")
        if not pic: err.append(f"{name}: no `- Picture:`")
        elif len(re.findall(r"\d", re.sub(r'"[^"]*"', "", pic[1])) and re.findall(r"[\d.]+(?=\s?(?:px|%|degrees|of the|x \d|cm|°))|y \d+|r \d+", pic[1])) < 3: err.append(f"{name}: Picture has fewer than 3 measures (px, %, y 900): say how big and where")
        ev = [(float(t), l) for t, l in re.findall(r"^- ([\d.]+) (.+)$", s, re.M)]
        if not ev: err.append(f"{name}: nothing happens in it (no `- 0.75 b1 …` lines)")
        for t, l in ev:
            if not a - .011 <= t <= b + .011: err.append(f"{name}: the event at {t} is outside the shot")
            if not re.search(MOTION, l) and "sound:" not in l: err.append(f"{name}: {t} has no curve (`drop` 0.5 s), spring or cause")
        events += [(t, l) for t, l in ev]
    if L and abs(prev - L) > .011: err.append(f"the shots end at {prev}, the film at {L}")
    ts = sorted({t for t, _ in events}); lim = max(2 * beat, 1.5) + .02
    for x, y in zip([0.] + ts, ts + [L]):
        if y - x > lim: err.append(f"nothing new happens from {x} to {y} s")
    if beat and ts:
        off = [t for t in ts if abs((t / (beat / 4) + .5) % 1 - .5) * beat / 4 > .021]
        if len(off) > len(ts) / 3: err.append(f"{len(off)} of {len(ts)} event times are off the sixteenth grid: {off[:6]}")
    body = "\n".join(l for l in text.splitlines() if not l.startswith("- Never"))
    if w := sorted({x.lower() for x in re.findall(MOOD, body, re.I)}): err.append("mood words tell the builder nothing; replace with a measure: " + ", ".join(w))
    ours = re.sub(r"\"[^\"\n]*\"|“[^”\n]*”|\b(skin|low|mid|high|taper|drop|burst) fades?\b|\bfade haircuts?\b", "", "\n".join(l for l in body.splitlines() if not re.match(r"- (Says|Story|Means):", l)), flags=re.I)   # the script's words and a barber's fade are no transition
    if re.search(r"\b(fades?|crossfades?|dissolves?)\b", ours, re.I): err.append("a fade: make it grow from something, leave past an edge, or be covered")
    if strict: e, w = strict_check(shown, L or prev or 1, head.get("Pace", ""), script); err += e; warn += w
    if strict and exact: err += exact_check(text, shown)
    if strict and cards is not None:
        named = {name: {int(n) for n in re.findall(r"\bS(\d+)\b", " ".join(re.findall(rf"^- Cards:{VALUE}", s, re.M)))} if re.search(r"^- Cards:", s, re.M) else None for name, _, _, s in shown}; used = set().union(*filter(None, named.values()))
        err += [f"{name}: no `- Cards:`: name the cards of visuals.md it shows, `- Cards: S2, S3`, or `none`" for name, n in named.items() if n is None]
        if gone := sorted(used - cards): err.append(f"visuals.md has no card S{', S'.join(map(str, gone))}")
        if left := sorted(cards - used): err.append(f"no shot shows card S{', S'.join(map(str, left))}: name it in the `- Cards:` of its shot")
    if cues is not None:
        c = [q["t"] for q in cues.get("cues", [])]
        for t, l in events:
            if re.search(r"sound:(?!\s*none\b)", l) and not any(abs(q - t) <= .16 for q in c): err.append(f"no cue in cues.json within 0.16 s of {t}: {l[:60]}")
        for q in c:
            if not any(q - t >= -.1 and q - t <= .7 for t in ts): warn.append(f"the cue at {q} belongs to no event in the spec")
    if "World" not in head: warn.append("no `- World:` line: ground, material, type, camera, law of motion, sound family. Compare the six with the last three films")
    if "Pace" not in head: warn.append(f"no `- Pace:` line: say how many new pictures (14-20 per 15 s is lively), or `calm because ...`" + (f". {len(shots)} shots in {L:g} s will feel slow unless each one changes its picture inside" if shots and L / len(shots) > 1.8 else ""))
    if cues is not None and not any("sound:" in l for _, l in events): warn.append("sound: NOT RUN (no event names a sound)")
    elif not re.search(r"sound:", text): warn.append("no event names a sound")
    return err, warn

GOOD = """# Film: Dot
- Length: 3 s · 1080x1920 · 30 fps
- Story: a dot
- Thread: dot
- World: paper, ink, Geist, still, springs, wood
- Pace: calm because it is a test
- Grid: 120 BPM (beat 0.5 s)
- Look: #FFFFFF paper, #111111 ink, #E05A2A dot
- Never: fades
## Beats
### 0.00-1.50 · One
- Picture: the dot is 200 px wide at y 900, 20 % from the left
- 0.00 b0 the dot drops · `drop` 0.5 s · sound: tap
- 1.00 b2 it splits · `spread` 0.4 s
### 1.50-3.00 · Two
- From: the dot opens
- Picture: ring 400 px, stroke 20 px, y 960
- 2.00 b4 ring closes · spring 2 Hz
"""
def selfcheck():
    assert check(GOOD) == ([], []), check(GOOD)
    for bad, want in [(GOOD.replace("- From: the dot opens\n", ""), "From"), (GOOD.replace("### 1.50-", "### 1.70-"), "starts at"), (GOOD.replace("`drop` 0.5 s · sound: tap", "falls"), "no curve"),
                      (GOOD.replace("the dot drops", "the dot fades in"), "fade"), (GOOD.replace("- 1.00 b2 it splits · `spread` 0.4 s\n", ""), "nothing new"), (GOOD.replace("it splits", "a premium split"), "mood"),
                      (GOOD.replace("the dot is 200 px wide at y 900, 20 % from the left", "the dot, big"), "measures"), (GOOD.replace("- Never: fades\n", ""), "Never"), (GOOD.replace("- Thread: ", "- Thread: <"), "short name")]:
        assert any(want in e for e in check(bad)[0]), (want, check(bad))
    assert check(GOOD.replace("- Thread:", "- Hero:")) == ([], []) and check(GOOD.replace("- From: the dot opens", "- Cut: the tap sounds again").replace("ring closes", "a bell rings")) == ([], [])
    assert not check(GOOD.replace("- Pace: calm because it is a test\n", ""))[0] and "Pace" in check(GOOD.replace("- Pace: calm because it is a test\n", ""))[1][0]
    assert any("no cue" in e for e in check(GOOD, {"cues": [{"t": 2.}]})[0])
    full = GOOD.replace("- Picture: the dot", "- Says: ایک نقطہ گرتا ہے۔\n- Means: something small begins\n- Frame: macro\n- Moves: lead the dot drops -> follow dust 3 f later -> rest while the ink spreads\n- Camera: punch\n- Picture: the dot").replace(
        "- Picture: ring", "- Says: It opens - \"wide\".\n- Means: there is room for you\n- Frame: full-bleed\n- Moves: lead the ring closes -> follow the paper 2 f later -> rest while the paper settles\n- Camera: still\n- Picture: ring")
    line = "ایک نقطہ گرتا ہے۔\nIt opens – “wide”."; assert check(full, strict=True, script=line) == ([], []), check(full, strict=True, script=line)
    for bad, want in [(full.replace("something small begins", "نقطہ گرتا ہے"), "again"), (full.replace("Camera: punch", "Camera: drone"), "drone"), (full.replace("گرتا", "ہے"), "script line 1")]:
        assert any(want in e for e in check(bad.replace("calm because it is a test", "3 pictures"), strict=True, script=line)[0]), want
    for soft, want in [(full.replace("full-bleed", "macro"), "same Frame"), (full.replace("rest while the ink spreads", "rest 3 s"), "keeps moving")]:
        e, w = check(soft.replace("calm because it is a test", "3 pictures"), strict=True, script=line); assert not e and any(want in x for x in w), (want, e, w)
    filler = full.replace("## Beats", "## Sheet\n- Style: clean product\n- Build: disc 200 px, rim 6 px, lit #F28A4B, shade #C9481F, dips 8 % when hit\n- Light: from 10 o'clock, shadow 40 px\n- Layers: far glow 0.3 · middle dot 1 · near dust 1.6\n- Motion: arrive 0.3 s, land 0.36 s, leave 0.2 s\n- Sound: wood, never a whoosh\n\n## Beats")
    e = " | ".join(check(filler, strict=True, script=line, exact=True)[0]); assert "sheet" not in e and all(w in e for w in ("nothing in Picture changes", "Camera has no start", "what caused it")), e
    e = " | ".join(check(filler.replace("- Means: something", "- Cards: S1, S9\n- Means: something"), strict=True, script=line, cards={1, 2})[0]); assert all(w in e for w in ("Two: no `- Cards:`", "no card S9", "shows card S2")), e
    print("PASS spec_check.py selfcheck")

if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); a.add_argument("spec", nargs="?"); a.add_argument("--cues"); a.add_argument("--strict", nargs="?", const="on"); a.add_argument("--selfcheck", action="store_true"); a = a.parse_args()
    if a.selfcheck: selfcheck(); sys.exit()
    if a.strict not in (None, "on", "auto") and not a.spec: a.spec, a.strict = a.strict, "on"      # `--strict spec.md`
    if not a.spec: sys.exit(__doc__)
    if a.strict not in (None, "on", "auto"): sys.exit(f"--strict {a.strict}: write --strict or --strict auto")
    d = Path(a.spec).parent; strict = a.strict == "on" or a.strict == "auto" and (d / "brief.md").is_file(); script = d / "script.txt"
    try: spec, cues, said = read(a.spec), read(a.cues) if a.cues else None, read(script) if strict and script.is_file() else None
    except ValueError as x: print("FAIL", x); sys.exit(1)
    e, w = check(spec, json.loads(cues) if a.cues else None, strict, said, bool(strict) and exact(d, spec), cards_in(d) if strict else None)
    if a.strict and not strict: w.append("strict: off (no brief.md beside the spec)")
    for x in e: print("FAIL", x)
    for x in w: print("note", x)
    print("FAIL" if e else "PASS", f"{len(e)} to fix"); sys.exit(bool(e))
