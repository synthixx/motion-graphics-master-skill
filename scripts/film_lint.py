"""film_lint.py: catch the mechanical "never ship" items in a Remotion film's source before you render (taste.md).
usage: python film_lint.py <project dir or .tsx files…>      exit 0 = PASS, 1 = FAIL
       python film_lint.py --selfcheck
Scans src/*.tsx (not src/moves/, which are library code) with comments removed. FAIL = must fix, WARN = say why it's right.
  FAIL  nondeterminism (Math.random, Date.now, CSS transition/animation): Studio and render differ
  FAIL  emoji in on-screen strings (build the object or use a real icon)
  FAIL  HUD counters ("01 / 04", "STEP 2", "SCENE 3") and production metadata (timecodes, fps, BPM, 1080p, 4K)
  WARN  tracked caps (uppercase + letterSpacing >= 0.1em / 4px): a label, not a film; fine for one real sign or stamp
  WARN  typed text (.slice(0, …) / substring(0, …) on a string): only inside the product's own input, never a headline
  WARN  slogan copy ("Unlock", "Meet X", "the future of", "Not just", "game-changer", "revolutioni[sz]e")
"""
import re, sys
from pathlib import Path

FAILS = [
    (r"Math\.random\s*\(|Date\.now\s*\(", "nondeterministic: Math.random/Date.now (seed it from the index or frame)"),
    (r"\btransition\s*:\s*['\"`]|\banimation\s*:\s*['\"`]", "CSS transition/animation: drive it from the frame instead"),
]
STRING = r"'(?:[^'\\\n]|\\.)*'|\"(?:[^\"\\\n]|\\.)*\"|`(?:[^`\\]|\\.)*`|>[^<>{}\n]+<"   # literals + JSX text
TEXT_FAILS = [
    (r"\b0?\d{1,2}\s*/\s*0?\d{1,2}\b(?!\s*[%)\d])", "HUD counter like '01 / 04': the viewer never needs it"),
    (r"\b(?:STEP|SCENE|PART|CHAPTER|SHOT)\s*\d", "scene/step label: page chrome"),
    (r"\b\d{1,2}:\d{2}:\d{2}\b|\b\d{2,3}\s?fps\b|\b\d{2,3}\s?BPM\b|\b(?:1080p|2160p|720p|4K)\b", "production metadata (timecode, fps, BPM, resolution)"),
    (r"[\U0001F300-\U0001FAFF☀-➿]", "emoji in on-screen text: build the object or use a real icon"),
]
TEXT_WARNS = [
    (r"\bUnlock\b|\bMeet [A-Z]|the future of|\bNot just\b|game[- ]changer|revolutioni[sz]e", "slogan copy: say it the way a person would"),
]
WARNS = [
    (r"textTransform\s*:\s*['\"]uppercase['\"][^}]{0,160}letterSpacing\s*:\s*(?:['\"]?(?:0?\.[1-9]\d*|[1-9][\d.]*)em|['\"]?(?:[4-9]|\d{2,})(?:px)?\b)"
     r"|letterSpacing\s*:\s*(?:['\"]?(?:0?\.[1-9]\d*|[1-9][\d.]*)em|['\"]?(?:[4-9]|\d{2,})(?:px)?\b)[^}]{0,160}textTransform\s*:\s*['\"]uppercase['\"]",
     "tracked caps label"),
    (r"\.(?:slice|substring)\(\s*0\s*,", "typed text"),
]


def strip_comments(src: str) -> str:
    src = re.sub(r"/\*.*?\*/", lambda m: "\n" * m.group(0).count("\n"), src, flags=re.S)
    return re.sub(r"(?<![:'\"`\\])//[^\n]*", "", src)  # keep URLs (http://) inside strings


def lint(src: str, name: str = "src"):
    s = strip_comments(src)
    line = lambda i: s.count("\n", 0, i) + 1
    fails, warns = [], []
    for rx, msg in FAILS:
        fails += [f"{name}:{line(m.start())}: {msg}" for m in re.finditer(rx, s)]
    for rx, msg in WARNS:
        warns += [f"{name}:{line(m.start())}: {msg}" for m in re.finditer(rx, s)]
    for lit in re.finditer(STRING, s):
        t = lit.group(0)
        if re.match(r"^['\"`](?:\.{0,2}/|https?:|[a-z-]+\.(?:png|jpe?g|svg|webp|mp[34]|wav|json))", t):
            continue  # paths and file names are not on-screen text
        for rx, msg in TEXT_FAILS:
            if re.search(rx, t):
                fails.append(f"{name}:{line(lit.start())}: {msg}: {t[:40]}")
        for rx, msg in TEXT_WARNS:
            if re.search(rx, t):
                warns.append(f"{name}:{line(lit.start())}: {msg}: {t[:40]}")
    return fails, warns


def files(args):
    out = []
    for a in args:
        p = Path(a)
        if p.is_dir():
            out += sorted(x for x in (p / "src").glob("*.tsx") if x.is_file())
        elif p.suffix == ".tsx":
            out.append(p)
    return out


def selfcheck():
    bad = """const a = Math.random();
<div style={{ transition: 'all .3s' }}>01 / 04</div>
<span style={{ textTransform: 'uppercase', letterSpacing: '0.3em' }}>{'SCENE 2'}</span>
const t = 'Unlock your future 🚀'; const typed = title.slice(0, n); const tc = "00:01:12";"""
    f, w = lint(bad, "bad")
    j = " | ".join(f + w)
    for s in ("Math.random", "transition", "HUD counter", "scene/step", "emoji", "metadata", "tracked caps", "typed text", "slogan"):
        assert s in j, (s, j)
    good = """// 01 / 04 in a comment is fine, so is Math.random() here
import x from './moves/a'; const src = staticFile('img/plate-1895.jpg');
<div style={{ letterSpacing: '0.02em', transform: `scale(${s})` }}>His wife's hand, 22 Dec 1895</div>
const pct = '10%'; const ratio = `${a / b}`; const url = 'https://example.org/a/b';"""
    f, w = lint(good, "good")
    assert not f and not w, (f, w)
    print("selfcheck ok")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    if "--selfcheck" in sys.argv:
        selfcheck(); sys.exit()
    fs = files(sys.argv[1:] or ["."])
    if not fs:
        print("no .tsx files found (give the project dir or files)"); sys.exit(1)
    F, W = [], []
    for p in fs:
        f, w = lint(p.read_text(encoding="utf-8"), str(p))
        F += f; W += w
    for x in W: print("WARN " + x)
    print("FAIL\n- " + "\n- ".join(F) if F else f"PASS ({len(fs)} files)")
    sys.exit(1 if F else 0)
