"""lexicon.py: what the viewer SEES vs what the voice SAYS (V12). Stops TTS reading "JARVIS" as J-A-R-V-I-S.

usage: python lexicon.py check script.txt [--lexicon lexicon.json]          FAIL on an all-caps word with no entry
       python lexicon.py speak script.txt [--lexicon lexicon.json] --out tts.txt   the text the TTS reads
       python lexicon.py vo words.json [--lexicon lexicon.json]               FAIL when the voice spelled a word out
       python lexicon.py --selfcheck
lexicon.json: {"JARVIS": {"spoken": "Jarvis", "say": "JAR-vis"}, "SQL": {"spoken": "sequel"}}
  display = the key (screen, captions, plan), spoken = what the TTS reads (same word count), say = a human hint.
Initialisms meant to be spelled (AI, API, USB…) are known and pass. Captions keep the display spelling: align.py restores
script spelling, so align against script.txt and give the TTS tts.txt (`script_check.py script.txt --tts tts.txt`).
"""
import argparse
import json
import re
import sys
from pathlib import Path

# read letter by letter on purpose; everything else in ALL CAPS needs a lexicon entry
INITIALISMS = set("""AI API UI UX PC TV US UK EU UN USA CEO CTO CFO GPU CPU RAM SSD USB PDF URL HTML CSS JS SQL SDK CLI
IDE OS iOS VR AR XR GPS SMS ID IQ DNA FBI CIA BBC CNN MIT IBM HP LG BMW NBA NFL FAQ DIY ETA ASAP OK AM PM AC DC LED LCD HD
UHD FPS MP3 MP4 GIF PNG JPG AWS GCP LLM GPT RPA SaaS B2B B2C KPI ROI SEO HR PR QA QR YC""".split())
CAPS = re.compile(r"\b[A-Z][A-Z0-9]{1,}\b")


def load(path):
    p = Path(path) if path else None
    return json.loads(p.read_text(encoding="utf-8")) if p and p.is_file() else {}


def check(lines, lex):
    """all-caps words that are neither known initialisms nor in the lexicon"""
    out, seen = [], set()
    for i, line in enumerate(lines, 1):
        for w in CAPS.findall(line):
            if w in INITIALISMS or w in lex or w in seen or w.isdigit():
                continue
            seen.add(w)
            out.append({"line": i, "word": w})
    return out


def spoken_line(line, lex):
    """replace display words by their spoken form (whole words only, so JARVIS-style → Jarvis-style)"""
    for disp, entry in lex.items():
        spoken = entry.get("spoken") if isinstance(entry, dict) else str(entry)
        if spoken:
            line = re.sub(rf"(?<![\w]){re.escape(disp)}(?![\w])", spoken, line)
    return line


def _norm(t):
    return re.sub(r"[^a-z0-9]", "", t.lower())


def spelled_out(words, displays):
    """display words the voice read letter by letter (J A R V I S as separate single-letter words)"""
    toks = [_norm(w.get("text", "")) for w in words]
    hits = []
    for disp in displays:
        letters = list(_norm(disp))
        n = len(letters)
        if n < 2:
            continue
        joined = ["".join(toks[i:i + k]) for i in range(len(toks)) for k in range(n, 1, -1) if i + k <= len(toks)
                  and all(len(t) <= 2 for t in toks[i:i + k])]
        if _norm(disp) in joined:
            hits.append(disp)
    return hits


def selfcheck():
    lex = {"JARVIS": {"spoken": "Jarvis"}}
    assert [p["word"] for p in check(["Tony Stark's JARVIS and the API."], {})] == ["JARVIS"]
    assert check(["Tony Stark's JARVIS."], lex) == []
    assert spoken_line("our JARVIS-style JARVIS", lex) == "our Jarvis-style Jarvis"
    assert spelled_out([{"text": c} for c in "JARVIS"], ["JARVIS"]) == ["JARVIS"]
    assert spelled_out([{"text": "Jarvis"}], ["JARVIS"]) == []
    print("selfcheck ok")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", nargs="?", choices=["check", "speak", "vo"])
    ap.add_argument("path", nargs="?")
    ap.add_argument("--lexicon")
    ap.add_argument("--out")
    ap.add_argument("--selfcheck", action="store_true")
    a = ap.parse_args()
    if a.selfcheck:
        return selfcheck()
    if not a.cmd or not a.path:
        ap.error("give a command and a file")
    src = Path(a.path)
    lex = load(a.lexicon or src.with_name("lexicon.json"))
    if a.cmd == "vo":
        words = json.loads(src.read_text(encoding="utf-8")).get("words", [])
        caps = sorted(lex)  # lexicon words must never be spelled out
        bad = spelled_out(words, caps)
        for w in bad:
            print(f"FAIL {w}: the voice read it letter by letter; check lexicon.json and regenerate the voice from tts.txt")
        print("PASS" if not bad else "FAIL")
        return sys.exit(1 if bad else 0)
    lines = [l for l in src.read_text(encoding="utf-8").splitlines()]
    if a.cmd == "check":
        probs = check(lines, lex)
        for p in probs:
            print(f"FAIL line {p['line']}: {p['word']} is all caps with no lexicon entry; a TTS may spell it letter by letter. "
                  f'Add to lexicon.json: "{p["word"]}": {{"spoken": "...", "say": "..."}}')
        print("PASS" if not probs else "FAIL")
        return sys.exit(1 if probs else 0)
    probs = check(lines, lex)
    if probs:
        print("FAIL: add these to lexicon.json first: " + ", ".join(p["word"] for p in probs))
        return sys.exit(1)
    out = Path(a.out or src.with_name("tts.txt"))
    out.write_text("\n".join(spoken_line(l, lex) for l in lines) + "\n", encoding="utf-8")
    print(f"PASS wrote {out}")


if __name__ == "__main__":
    main()
