"""sync_check.py: what is SAID is what is SEEN. Checks the word → picture sync at plan, code and render level.
usage:
  python sync_check.py vo     script.txt words.json             the voice said the script: missing / extra / changed words
  python sync_check.py words  words.json                         word map: every content word with its time (paste into planning)
  python sync_check.py plan   plan.md words.json                 every number/name/keyword of each shot has a cue, every cue is spoken there
  python sync_check.py code   plan.md <project dir>              every cue word is timed with wf('word') in src/*.tsx (not guessed frames)
  python sync_check.py render plan.md words.json preview.mp4     the picture really changes within -3..+6 f of each cue word
  python sync_check.py --selfcheck
A cue is written in the plan as  on 'word'  (or on "two words"; the first word is the timing key), anywhere in a shot block.
Key words a shot must cue (or show on screen in its Words field): numbers, names (capitalised, not sentence-first), **bold** words.
Shots marked `- Motion: hold …` need no cue (a deliberate still).
"""
import json, re, sys
from pathlib import Path

CUE = re.compile(r"""\bon\s+['"‘“]([^'"’”]+)['"’”]""", re.I)
NUMW = r"(?:\d[\d,.:%]*|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|twenty|thirty|forty|fifty|hundred|thousand|million|billion|trillion|percent)"
STOP = set("""a an the and or but so of to in on at for with by from as is was are were be been it its this that these those he she
they we you i his her their our your him them me my not no yes do did does have has had will would can could just very then than
into out up down over about after before again also all any each more most some such only own same too s t""".split())


def key(s):
    """timing key: lower case, punctuation dropped, a possessive ("OpenAI's", curly too) matches the bare cue"""
    return re.sub(r"'s$", "", re.sub(r"[^\w%$'-]", "", s.lower().replace("’", "'")))


def load_words(p):
    d = json.loads(Path(p).read_text(encoding="utf-8"))
    return d["words"], d.get("lines", [])


def word_map(words, lines):
    out, li = [], 0
    for w in words:
        while lines and li < len(lines) - 1 and w["start"] >= lines[li + 1]["start"] - 1e-3:
            li += 1
        k = key(w["text"])
        if k and k not in STOP and (len(k) > 2 or re.fullmatch(NUMW, k)):
            out.append((li + 1, w["start"], w["text"]))
    return out


def shots(plan):
    """[(tag, first_line, last_line, block_text)] for V1 (S<n>) and V2 (B · L<a>-<b>) plans"""
    res = []
    for n, b in enumerate(re.split(r"^### ", plan, flags=re.M)[1:], 1):
        head = b.splitlines()[0]
        r = re.search(r"·\s*L(\d+)(?:\s*[-–]\s*L?(\d+))?\s*·", head)
        a, z = (int(r.group(1)), int(r.group(2) or r.group(1))) if r else (n, n)
        res.append((head.split("·")[0].strip(), a, z, b))
    return res


def must_cue(text):
    """key words in the spoken text of a shot: numbers, names (not sentence-first). A multi-word name
    ("Wilhelm Röntgen", "Anna Bertha") is ONE group: cueing any part of it covers it."""
    toks = re.findall(r"[\w'’-]+|[^\w\s]", text)
    out, first, prev_name = [], True, False
    for t in toks:
        if not re.match(r"\w", t):
            first = first or t in ".!?:"; prev_name = False; continue
        name = not first and t[0].isupper() and t != "I"
        if re.fullmatch(NUMW, t.lower()):
            out.append([key(t)])
        elif name and prev_name and out:
            out[-1].append(key(t))
        elif name:
            out.append([key(t)])
        prev_name, first = name, False
    return out


def check_plan(plan, words, lines):
    errs, notes = [], []
    spoken = {}  # line no → set of keys
    for ln, _, t in word_map(words, lines):
        spoken.setdefault(ln, set()).add(key(t))
    allk = {key(w["text"]) for w in words}
    for tag, a, z, b in shots(plan):
        q = re.search(r'"(.+)"', b.splitlines()[0])
        cues = [c.strip() for c in CUE.findall(b)]
        wm = re.search(r"^- Words:(.*)$", b, re.M)  # words shown on screen count as shown
        bold = [key(x) for x in re.findall(r"\*\*([^*]+)\*\*", b) for x in x.split()] + [key(x) for x in (wm.group(1).split() if wm else [])]
        hold = re.search(r"^- Motion:\s*hold", b, re.M | re.I)
        if not cues and not hold:
            errs.append(f"{tag}: no cue word: write on 'word' → what changes, so the picture moves when it is said")
        span = set().union(*[spoken.get(i, set()) for i in range(a, z + 1)]) if spoken else allk
        for c in cues:
            k = key(c.split()[0])
            if k not in span and k not in allk:
                errs.append(f"{tag}: cue '{c}' is never spoken (check the spelling in words.json)")
            elif k not in span:
                notes.append(f"{tag}: cue '{c}' is spoken, but not in L{a}{f'-{z}' if z > a else ''}")
        covered = {key(w) for c in cues for w in c.split()} | set(bold)
        for grp in must_cue(q.group(1) if q else ""):
            if not covered.intersection(grp) and not hold:
                errs.append(f"{tag}: key word '{' '.join(grp)}' is spoken but nothing shows it (add a cue or put it in Words)")
    return errs, notes


def check_vo(script_text, words):
    """diff the script against what the voice said; only content-word differences fail"""
    import difflib
    a = [key(w) for w in script_text.split() if key(w)]
    b = [key(w["text"]) for w in words if key(w["text"])]
    errs, notes = [], []
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if op == "equal":
            continue
        said, want = " ".join(b[j1:j2]), " ".join(a[i1:i2])
        msg = {"delete": f"missing in the voice: '{want}'", "insert": f"extra in the voice: '{said}'",
               "replace": f"script '{want}' → voice '{said}'"}[op] + f" (script word {i1 + 1})"
        content = [x for x in a[i1:i2] + b[j1:j2] if x not in STOP]
        (errs if content else notes).append(msg)
    return errs, notes


def check_code(plan, src_text):
    have = {key(m) for m in re.findall(r"""wf\(\s*['"`]([^'"`]+)['"`]""", src_text)}
    errs = []
    for tag, _, _, b in shots(plan):
        for c in CUE.findall(b):
            ks = [key(w) for w in c.split()]
            if not any(k in have for k in ks):
                errs.append(f"{tag}: cue '{c}' has no wf('{c.split()[0]}') in the code: time it to the word, not a guessed frame")
    return errs, len(have)


def cue_words(plan, words, lines):
    """(tag, cue, word) for every cue, the word searched first inside the shot's lines"""
    out = []
    for tag, a, z, b in shots(plan):
        lo = lines[a - 1]["start"] - 0.05 if lines and a - 1 < len(lines) else 0
        hi = lines[z - 1]["end"] + 0.05 if lines and z - 1 < len(lines) else 1e9
        for c in CUE.findall(b):
            k = key(c.split()[0])
            w = next((w for w in words if key(w["text"]) == k and lo <= w["start"] <= hi), None) or next((w for w in words if key(w["text"]) == k), None)
            out.append((tag, c, w))
    return out


def cadence(plan, words, lines):
    """picture changes = shot starts + cue words; equal gaps between them read as slides (CV < 0.25)"""
    t = {lines[a - 1]["start"] for _, a, _, _ in shots(plan) if lines and a - 1 < len(lines)}
    t |= {w["start"] for _, _, w in cue_words(plan, words, lines) if w}
    t = sorted(t)
    g = [b - a for a, b in zip(t, t[1:]) if b - a > 0.05]
    if len(g) < 3:
        return None, g
    m = sum(g) / len(g)
    return (sum((x - m) ** 2 for x in g) / len(g)) ** 0.5 / m, g


def check_render(plan, words, lines, d, fps):
    import numpy as np
    errs, hits, n = [], 0, 0
    for tag, c, w in cue_words(plan, words, lines):
            if not w:
                continue
            n += 1
            f = int(round(w["start"] * fps))
            win = d[max(0, f - 4):f + 6]  # d[i] = change from frame i to i+1 → frames f-3..f+6
            base = np.concatenate([d[max(0, f - 45):max(0, f - 5)], d[f + 8:f + 45]])
            ref = float(np.median(base)) if len(base) else 0.0
            if len(win) and float(win.max()) >= max(0.35, 1.6 * ref):
                hits += 1
            else:
                errs.append(f"{tag}: on '{c}' ({w['start']:.2f} s, f{f}) the picture doesn't change (peak {float(win.max()) if len(win) else 0:.2f} vs {ref:.2f} around)")
    return errs, hits, n


def selfcheck():
    import numpy as np
    words = [{"text": t, "start": i * 0.5, "end": i * 0.5 + 0.4} for i, t in enumerate("In 1895 Röntgen saw a glowing screen. Then his wife Anna came.".split())]
    lines = [{"text": "", "start": 0, "end": 3.4}, {"text": "", "start": 3.5, "end": 6.0}]
    wm = word_map(words, lines)
    assert (1, 0.5, "1895") in wm and all(t.lower() not in STOP for _, _, t in wm) and wm[-1][0] == 2, wm
    good = ('### B1 · L1 · "In 1895 Röntgen saw a glowing screen."\n- Picture: date card; on \'Röntgen\' his portrait; on "glowing screen" it lights\n- Words: **1895**\n'
            '### B2 · L2 · "Then his wife Anna came."\n- Motion: hold — her photo, 40 f\n')
    e, _ = check_plan(good, words, lines)
    assert e == [], e
    bad = good.replace("on 'Röntgen' his portrait; ", "on 'Rontgen' his portrait; ").replace("- Motion: hold — her photo, 40 f", "- Picture: a hand")
    j = " | ".join(check_plan(bad, words, lines)[0])
    for s in ("cue 'Rontgen' is never spoken", "key word 'röntgen'", "B2: no cue word", "key word 'anna'"):
        assert s in j, (s, j)
    ce, nk = check_code(good, "const a = wf('Röntgen'); const b = wf(\"glowing\");")
    assert ce == [] and nk == 2, ce
    assert "no wf('glowing')" in " | ".join(check_code(good, "wf('Röntgen')")[0])
    d = np.full(200, 0.2); d[30] = 3.0  # Röntgen at 1.0 s = f30 changes, glowing at 2.5 s = f75 doesn't
    re_, hits, n = check_render(good, words, lines, d, 30)
    assert n == 2 and hits == 1 and "on 'glowing screen'" in re_[0], re_
    cv, g = cadence(good, words, lines)
    assert g == [1.0, 1.5, 1.0] and abs(cv - 0.2) < 0.01, (cv, g)  # changes at 0, 1.0, 2.5, 3.5 s
    even = "".join(f'### B{i} · L1 · "x"\n- Picture: on \'{t}\' it moves\n' for i, t in enumerate(["1895", "Röntgen", "saw"]))
    assert cadence(even, words, lines)[0] < 0.01  # 0.5 s gaps, a metronome
    ve, vn = check_vo("Then his wife, Anna, came to the lab.", [{"text": t} for t in "Then his wife Ana came to a lab".split()])
    assert len(ve) == 1 and "'anna' → voice 'ana'" in ve[0] and len(vn) == 1, (ve, vn)
    print("selfcheck ok")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    a = sys.argv[1:]
    if not a or a[0] == "--selfcheck":
        selfcheck(); sys.exit()
    mode = a[0]
    if mode == "vo":
        errs, notes = check_vo(Path(a[1]).read_text(encoding="utf-8"), load_words(a[2])[0])
        for x in notes: print("NOTE " + x)
        print("FAIL (re-voice the line or fix the spelling in words.json)\n- " + "\n- ".join(errs) if errs else "PASS")
        sys.exit(1 if errs else 0)
    if mode == "words":
        w, l = load_words(a[1]); cur = 0
        for ln, t, txt in word_map(w, l):
            if ln != cur:
                print(f"\nL{ln}:", end=""); cur = ln
            print(f"  {txt} {t:.2f}", end="")
        print(); sys.exit()
    plan = Path(a[1]).read_text(encoding="utf-8")
    if mode == "plan":
        errs, notes = check_plan(plan, *load_words(a[2]))
        for x in notes: print("NOTE " + x)
        cv, g = cadence(plan, *load_words(a[2]))
        if cv is not None:
            print(f"{'WARN' if cv < 0.25 else 'ok  '} cadence: {len(g)} picture changes, gaps {min(g):.2f}-{max(g):.2f} s, CV {cv:.2f}"
                  + (" (< 0.25: even gaps read as slides; merge two short beats or split a long one with a cue)" if cv < 0.25 else ""))
            if max(g) > 6:
                print(f"WARN cadence: a {max(g):.1f} s stretch with no planned picture change (sections run 3-6 s): add a cue inside it")
    elif mode == "code":
        src = "\n".join(p.read_text(encoding="utf-8") for p in sorted((Path(a[2]) / "src").glob("*.tsx")))
        errs, nk = check_code(plan, src)
        print(f"{nk} words timed with wf() in src/")
    elif mode == "render":
        sys.path.insert(0, str(Path(__file__).parent))
        import numpy as np
        from motion_check import frames
        F, fps = frames(a[3])
        d = np.abs(np.diff(F, axis=0)).mean(axis=(1, 2))
        errs, hits, n = check_render(plan, *load_words(a[2]), d, fps)
        print(f"{hits}/{n} cue words change the picture on time")
        if n and hits / n >= 0.8:
            for x in errs: print("WARN " + x)
            errs = []
    else:
        print(__doc__); sys.exit(2)
    print("FAIL\n- " + "\n- ".join(errs) if errs else "PASS")
    sys.exit(1 if errs else 0)
