"""locale_check.py: Urdu / Arabic-script films render right, or fail before render.

usage: python locale_check.py [project dir]      (default .)
       python locale_check.py --selfcheck
Rules fire only when the film has Arabic-script text (its own src code, kit copies skipped, or public/audio/words.json).
English-only films get no extra demands.
  FAIL  a film file with Arabic-script text that never sets rtl (dir="rtl" / direction: 'rtl'): word order and
        punctuation come out mirrored
  FAIL  no font with Arabic-script glyphs (Noto Nastaliq Urdu, Noto Naskh Arabic, Amiri, Vazirmatn …, OFL) in
        public/fonts or named in the film: the browser falls back to a random system font
  FAIL  .split('') in a file with Arabic-script text: each letter in its own span loses its joined form;
        use TypeOn (kinetic.tsx, grapheme-safe, one shaped run) or whole words
  WARN  Array.from(x) / [...x] or letterSpacing in such a file: fine on arrays, wrong on Urdu text (joining breaks)
Kit Captions switch to rtl by themselves when the words are Arabic-script (captions.tsx captionDir).
"""
import json, re, sys, tempfile
from pathlib import Path

SKILL = Path(__file__).resolve().parent.parent
KIT = SKILL / "assets" / "kit"
ARABIC = re.compile("[؀-ۿݐ-ݿࢠ-ࣿﭐ-﷿ﹰ-﻿]")
RTL = re.compile(r"""\bdir\s*[=:]\s*\{?\s*['"]rtl|direction\s*:\s*['"]rtl""")
FONT = re.compile(r"nastaliq|naskh|arabic|urdu|amiri|vazir|lateef", re.I)
SPLIT = re.compile(r"""\.split\(\s*(?:''|""|``)\s*\)""")
SPREAD = re.compile(r"Array\.from\(\s*[\w.]+\s*\)|\[\s*\.\.\.[\w.]+\s*\]")
SPACING = re.compile(r"letterSpacing\s*:\s*['\"]?(?!0(?:\.0+)?(?:em|px)?['\"]?\s*[,}\s])-?[\d.]")  # any non-zero value


def film_files(project: Path):
    src = Path(project) / "src"
    for f in sorted(src.rglob("*.ts*")) if src.is_dir() else []:
        if f.suffix in (".ts", ".tsx") and not (KIT / f.relative_to(src)).exists():
            yield f


def check(project: Path):
    p = Path(project)
    errs, warns = [], []
    files = {f: f.read_text(encoding="utf-8") for f in film_files(p)}
    wj = p / "public" / "audio" / "words.json"
    words_ar = wj.is_file() and bool(ARABIC.search(wj.read_text(encoding="utf-8")))
    ar_files = [f for f, t in files.items() if ARABIC.search(t)]
    if not ar_files and not words_ar:
        return errs, warns
    fonts = [x.name for x in (p / "public" / "fonts").iterdir()] if (p / "public" / "fonts").is_dir() else []
    if not any(FONT.search(n) for n in fonts) and not any(FONT.search(t) for t in files.values()):
        errs.append("Urdu/Arabic-script text but no font with its glyphs: add Noto Nastaliq Urdu (or Noto Naskh Arabic, OFL) "
                    "to public/fonts and use it for that text")
    for f in ar_files:
        t, rel = files[f], f.relative_to(p).as_posix()
        if not RTL.search(t):
            errs.append(f"{rel}: Urdu/Arabic-script text without rtl (dir=\"rtl\" or direction: 'rtl'): word order comes out mirrored")
        if SPLIT.search(t):
            errs.append(f"{rel}: .split('') on a file with Urdu/Arabic-script text: per-letter spans lose their joined forms "
                        "(use TypeOn or whole words)")
        if SPREAD.search(t):
            warns.append(f"{rel}: Array.from(x) / [...x]: if x is Urdu text, letters lose their joined forms")
        if SPACING.search(t):
            warns.append(f"{rel}: letterSpacing on a file with Urdu/Arabic-script text: spacing breaks letter joining; set 0 for that text")
    if words_ar and not ar_files and not any(RTL.search(t) or "<Captions" in t for t in files.values()):
        errs.append("words.json is Urdu/Arabic-script but nothing in the film sets rtl (kit <Captions> does it by itself)")
    return errs, warns


def selfcheck():
    with tempfile.TemporaryDirectory() as t:
        p = Path(t)
        (p / "src").mkdir()
        (p / "src/Film.tsx").write_text("<h1>{'Go'.split('')}</h1>\n", encoding="utf-8")
        assert check(p) == ([], [])
        (p / "src/Film.tsx").write_text("<h1>{'سلام'.split('')}</h1>\n", encoding="utf-8")
        e = " | ".join(check(p)[0])
        assert "rtl" in e and "split" in e and "Nastaliq" in e, e
        (p / "src/Film.tsx").write_text("<h1 dir=\"rtl\" style={{ fontFamily: 'Noto Nastaliq Urdu' }}>سلام</h1>\n", encoding="utf-8")
        assert check(p) == ([], [])
    print("selfcheck ok")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    if "--selfcheck" in sys.argv:
        selfcheck(); sys.exit()
    e, w = check(Path(sys.argv[1] if len(sys.argv) > 1 else "."))
    for x in w:
        print("WARN ", x)
    for x in e:
        print("FAIL ", x)
    print("PASS" if not e else f"FAIL ({len(e)})")
    sys.exit(1 if e else 0)
