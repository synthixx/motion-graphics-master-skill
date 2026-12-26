#!/usr/bin/env python3
"""spec_check.py: is this film spec exact enough to build from? (format: references/film-spec.md)

  python spec_check.py spec.md [--cues cues.json]      exit 0 = PASS
  python spec_check.py --selfcheck

FAIL: a missing header line, a gap or overlap between shots, a shot with neither `From:` nor `Cut:`, a shot the thread is not in (unless a
`Cut:` line says what carries across), no event for longer than two beats (or 1.5 s), fewer than two thirds of the events on the beat grid, an event with no curve or cause, a Picture with
fewer than three measures, mood words instead of measures, a fade. With --cues: an event that names a sound but has no cue near it.
NOTE only: no `World:` or `Pace:` line, few shots with no reason given. `Thread:` and the older `Hero:` mean the same.
"""
import argparse, json, re, sys
from pathlib import Path
HEAD = ("Length", "Story", "Thread", "Grid", "Look", "Never")
MOOD = r"\b(premium|beautiful|stunning|cinematic|dynamic|modern|sleek|elegant|amazing|eye-catching|professional|high[- ]quality|smooth(?:ly)?|nice(?:ly)?|cool)\b"
MOTION = r"`[a-z]+`|\bspring\b|\bgravity\b|\bquintic\b|\blinear\b|\bbezier\b|\bwheel\b|\bcut\b|\bwith the\b|\bin time with\b"

def check(text, cues=None):
    err, warn = [], []; head = {m[1]: m[2] for m in re.finditer(r"^- (\w+): (.+)$", text.split("\n## ")[0], re.M)}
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
        prev = b; frm = re.search(r"^- From: (.+)$", s, re.M); pic = re.search(r"^- Picture: (.+)$", s, re.M)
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
    if re.search(r"\b(fades?|crossfades?|dissolves?)\b", body, re.I): err.append("a fade: make it grow from something, leave past an edge, or be covered")
    if cues is not None:
        c = [q["t"] for q in cues.get("cues", [])]
        for t, l in events:
            if "sound:" in l and not any(abs(q - t) <= .16 for q in c): err.append(f"no cue in cues.json within 0.16 s of {t}: {l[:60]}")
        for q in c:
            if not any(q - t >= -.1 and q - t <= .7 for t in ts): warn.append(f"the cue at {q} belongs to no event in the spec")
    if "World" not in head: warn.append("no `- World:` line: ground, material, type, camera, law of motion, sound family. Compare the six with the last three films")
    if "Pace" not in head: warn.append(f"no `- Pace:` line: say how many new pictures (14-20 per 15 s is lively), or `calm because ...`" + (f". {len(shots)} shots in {L:g} s will feel slow unless each one changes its picture inside" if shots and L / len(shots) > 1.8 else ""))
    if not re.search(r"sound:", text): warn.append("no event names a sound")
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
    assert any("no cue" in e for e in check(GOOD, {"cues": [{"t": 2.}]})[0]); print("PASS spec_check.py selfcheck")

if __name__ == "__main__":
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); a.add_argument("spec", nargs="?"); a.add_argument("--cues"); a.add_argument("--selfcheck", action="store_true"); a = a.parse_args()
    if a.selfcheck: selfcheck(); sys.exit()
    if not a.spec: sys.exit(__doc__)
    e, w = check(Path(a.spec).read_text(encoding="utf-8"), json.loads(Path(a.cues).read_text(encoding="utf-8")) if a.cues else None)
    for x in e: print("FAIL", x)
    for x in w: print("note", x)
    print("FAIL" if e else "PASS", f"{len(e)} to fix"); sys.exit(bool(e))
