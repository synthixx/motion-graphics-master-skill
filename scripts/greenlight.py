#!/usr/bin/env python3
"""greenlight.py: the producer looks before the user does, and nothing goes on without a yes.

  python greenlight.py ask <film> --gate story|shots|stills|film       the producer's prompt: which files to open, what to answer. Give it to a fresh agent
                                                                       on the strongest model; without one, open only those files and answer yourself
  python greenlight.py record <film> --gate G --by producer --verdict pass|redo --why "..." --weakest "..."
  python greenlight.py record <film> --gate G --by user --verdict pass|redo --said "<the user's own words>"      never for them
  python greenlight.py check <film> --gate G                           exit 0 = open, 3 = closed: it says what is missing
  python greenlight.py --selfcheck

Every yes is kept in <film>/gates.json with the SHA-256 of the files it was given for. Change one of them and that gate and the later ones close again;
the earlier ones stay open. `Mode: auto` in brief.md: the producer's yes is enough. The film gate never needs the user. No brief.md = an older film, no gates.
"""
import argparse, json, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import step_check
from critic_check import sha256_file
ME = Path(__file__).resolve(); RENDER = ME.parents[1] / "film/render.mjs"
GATES = {
    "story": (("brief.md", "story.md"), ("Would someone retell this to a friend in one sentence?", "Is there one person with one problem?", "Cover the name: is it still only this subject?", "Is the first second a reason to stay?")),
    "shots": (("script.txt", "spec.md", "storyboard.png"), ("Does every picture add something its sentence does not say?", "Would you miss every shot if it were deleted?", "Do all neighbours look different from each other?", "Does the last picture answer the first?")),
    "stills": (("out/still_*.jpg",), ("Would you stop scrolling at each of them?", "Is each better than a slide?", "One light, a real surface, one accent?", "Does it look different from the last film? (none to compare: yes)")),
    "film": (("out/film.mp4",), ("Did you stay awake to the end? If not: at which second did you get bored?", "Did everything that moved have a cause? If not: what moved without one?", "Is the weakest shot still good enough to post? Which one is it?", "Does every shot look different from the others? If not: which two look most alike?")),
}
ORDER = list(GATES); REDOS = "two redos used: go on with the best version and say what is weak"

def files(d, gate):
    """this gate's own evidence; a ValueError names what is not there"""
    out = []
    for n in GATES[gate][0]:
        found = sorted(d.glob(n)) if "*" in n else [d / n] if (d / n).is_file() else []
        if "*" in n and len(found) < 3: raise ValueError(f"gate {gate}: {len(found)} of three stills in {d / 'out'}: make the opening, the strongest shot and the ending: node \"{RENDER}\" \"{d}\" --still 0.1 --still <s> --still <s>")
        if not found: raise ValueError(f"gate {gate}: {n} is missing: make it first ({d / n})")
        out += found
    return out
def load(d):
    try: log = json.loads((d / "gates.json").read_text(encoding="utf-8")) if (d / "gates.json").exists() else {}
    except ValueError: log = None
    if not isinstance(log, dict) or not all(isinstance(v, list) and all(isinstance(x, dict) and {"by", "verdict"} <= x.keys() for x in v) for v in log.values()): raise ValueError(f"{d / 'gates.json'} cannot be read: delete it and record the verdicts again")
    return log
def last(log, gate, by): return next(((i, v) for i, v in reversed(list(enumerate(log.get(gate, [])))) if v["by"] == by), (-1, None))
def redos(log, gate):
    """the producer's redos since its last pass: when the user opens a gate again, a new round begins"""
    n = 0
    for v in log.get(gate, []):
        if v["by"] == "producer": n = n + 1 if v["verdict"] == "redo" else 0
    return n
def changed(d, gate, v):
    """files that are not the ones this verdict was given for"""
    seen = v.get("evidence", {}); need = [n for g in ORDER[:ORDER.index(gate) + 1] for n in GATES[g][0] if "*" not in n]
    return [n for n in dict.fromkeys([*need, *seen]) if n not in seen or not (d / n).is_file() or sha256_file(d / n) != seen[n]]

def low(d):
    """`- Budget: low`: the producer looks once, at the finished film. The user still says yes; with `Mode: auto` nobody else does, so there the producer stays"""
    f = step_check.read_form(d / "brief.md") if (d / "brief.md").is_file() else {}; return f.get("Budget", "").lower() == "low"
def closed(d, gate, log, by="user"):
    """why this gate alone is closed, or None. by="producer" asks only for the producer's half"""
    ask = f"python \"{ME}\" ask \"{d}\" --gate {gate}"; w = f"gate {gate} is closed: "; pi, p = last(log, gate, "producer"); ui, u = last(log, gate, "user")
    try: files(d, gate)
    except ValueError as e: return str(e)
    if low(d) and gate != "film" and step_check.read_form(d / "brief.md").get("Mode", "").lower() == "ask":
        if by == "producer" or u and u["verdict"] == "pass" and not changed(d, gate, u): return None
        return f"{w}the user said redo: \"{u['said']}\". Fix that and show it again" if u and u["verdict"] != "pass" else f"{w}the user must see {', '.join(f.name for f in files(d, gate))}. After their answer: python \"{ME}\" record \"{d}\" --gate {gate} --by user --verdict \"pass or redo\" --said \"<their words>\""
    if not p: return f"{w}the producer has not looked yet: {ask}"
    if p["verdict"] != "pass": return f"{w}the producer said redo: {p['why']} (weakest: {p['weakest']}). Fix that, then: {ask}"
    if by == "user" and u and ui > pi and u["verdict"] != "pass": return f"{w}the user said redo: \"{u['said']}\". Fix that, then: {ask}"
    if c := changed(d, gate, p): return f"{w}{', '.join(c)} changed after the yes. Show the new version again: {ask}"
    if by == "producer" or gate == "film" or step_check.read_form(d / "brief.md").get("Mode", "").lower() == "auto": return None
    if not u or u["verdict"] != "pass" or changed(d, gate, u):
        return f"{w}the producer said yes, now the user must see {', '.join(f.name for f in files(d, gate))}. After their answer: python \"{ME}\" record \"{d}\" --gate {gate} --by user --verdict \"pass or redo\" --said \"<their words>\""
def check(folder, gate, by="user"):
    """[] = open. A gate is open only while every gate before it is"""
    d = Path(folder).resolve()
    if not d.is_dir(): raise ValueError(f"there is no folder {d}")
    if not (d / "brief.md").is_file(): return []
    log = load(d); before = ORDER[:ORDER.index(gate)]
    return next(([x] for x in [*(closed(d, g, log) for g in before), closed(d, gate, log, by)] if x), [])

def ready(d, gate):
    if not (d / "brief.md").is_file(): raise ValueError("an older film (no brief.md): no gates, nothing to ask or record")
    if before := ORDER[:ORDER.index(gate)]:
        if e := check(d, before[-1]): raise ValueError(f"{gate} comes after {before[-1]}. " + e[0])
def record(folder, gate, by, verdict, why=None, weakest=None, said=None):
    d = Path(folder).resolve(); own = files(d, gate); ready(d, gate); log = load(d); given = lambda x: bool(x and re.search(r"\w|[^\x00-\u203f]", re.sub(r"<[^<>]*>", "", x)))        # a thumbs up is an answer
    if by == "user":
        if not given(said): raise ValueError("--said is missing: write the user's own words, `--said \"yes, but bigger text\"`. If they have not answered yet, ask them; never answer for them")
        if verdict == "pass" and (e := check(d, gate, "producer")): raise ValueError("the producer looks first. " + e[0])
    else:
        if not given(why): raise ValueError("--why is missing: one reason in one sentence, `--why \"...\"`")
        if not given(weakest): raise ValueError("--weakest is missing: name the weakest point, also when it is a pass, `--weakest \"...\"`")
        if verdict == "redo" and redos(log, gate) >= 2: raise ValueError(REDOS + ": --verdict pass --weakest \"<what is weak>\"")
    i = ORDER.index(gate); prior = (last(log, ORDER[i - 1], "producer")[1] or last(log, ORDER[i - 1], "user")[1])["evidence"] if i else {}
    v = {"by": by, "verdict": verdict, "why": why, "weakest": weakest, "said": said, "evidence": {**prior, **{f.relative_to(d).as_posix(): sha256_file(f) for f in own}}}
    log.setdefault(gate, []).append({k: x for k, x in v.items() if x is not None}); (d / "gates.json").write_text(json.dumps(log, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")

def ask(folder, gate):
    """the producer's prompt. story.md also holds the maker's reasons, so only the ideas themselves are copied in here"""
    d = Path(folder).resolve(); own = files(d, gate); ready(d, gate); text = ""; opens = [d / "brief.md", *(f for f in own if f.name not in ("brief.md", "story.md"))]
    if gate == "story":
        t = step_check.read(d / "story.md")
        if e := step_check.check(d, "story"): raise ValueError("the story is not ready for the producer:\n" + "\n".join(e))
        text = "\nThe three ideas:\n" + "".join(f"\nIdea {n} · {k}\n" + "".join(f"- {x}: {step_check.first(f[x])}\n" for x in step_check.IDEA) for n, k, f in step_check.ideas_in(t)) + f"\nChosen: {step_check.chosen(t)[1]}\n"
    if gate == "stills" and (old := sorted((p for p in d.parent.glob("*/out/sheet.jpg") if p.parents[1] != d), key=lambda p: p.stat().st_mtime)): text = f"\nThe last film, to compare: {old[-1]}\n"
    if gate == "film": text = f"\nIf you cannot play it, make pages of two pictures per second and open them all:\nffmpeg -y -v error -i \"{own[0]}\" -vf \"fps=2,scale=240:-2,tile=6x5\" \"{d / 'out'}/look_%d.jpg\"\n"
    q = "\n".join(f"{i}. {x}" for i, x in enumerate(GATES[gate][1], 1)); left = redos(load(d), gate) >= 2; verdict = "pass" if left else '"pass or redo"'; use = f"python \"{ME}\" record \"{d}\" --gate {gate} --by producer --verdict {verdict} --why \"<one reason>\" --weakest \"<the weakest point>\""
    return f"""You are the producer. You did not make this film and you make nothing now: you look and you decide.

Open only these files, all of them, and nothing else in the folder (the maker's reasons would steer you):
{chr(10).join(map(str, opens))}
{text}
First write one sentence per {'idea' if gate == 'story' else 'picture'}: what a stranger sees, not what it should mean.
Then answer each with yes or no and one short reason:
{q}

{'Note: ' + REDOS + '.' if left else 'One "no" is a redo.'} Name the weakest point even when you pass it. Then run, or send back these words:
{use}
"""

def selfcheck():
    import tempfile
    with tempfile.TemporaryDirectory() as t:
        d = Path(t).resolve(); (d / "out").mkdir(); assert check(d, "film") == []                                      # an older film
        for n in ("story.md", "script.txt", "spec.md", "storyboard.png", *(f"out/still_{i}.jpg" for i in range(3))): (d / n).write_text(n)
        (d / "brief.md").write_text("- Mode: ask\n"); p = dict(by="producer", verdict="pass", why="one person", weakest="the turn"); u = dict(by="user", verdict="pass", said="yes")
        assert "producer" in check(d, "story")[0]
        for g in ORDER[:3]: record(d, g, **p); assert "--said" in check(d, g)[0]; record(d, g, **u); assert not check(d, g), check(d, g)
        (d / "spec.md").write_text("new"); assert not check(d, "story") and all("spec.md" in check(d, g)[0] for g in ("shots", "stills", "film"))
        (d / "gates.json").unlink(); (d / "brief.md").write_text("- Mode: ask\n- Budget: low\n"); record(d, "story", **u); assert not check(d, "story") and "user must see" in check(d, "shots")[0]; record(d, "shots", **u); record(d, "stills", **u); (d / "out/film.mp4").write_text("x"); assert "producer has not looked" in check(d, "film")[0]
        (d / "gates.json").unlink(); (d / "brief.md").write_text("- Mode: ask\n"); record(d, "story", **p); record(d, "story", **u)
        for g, k, want in (("story", {**u, "said": ""}, "--said"), ("story", {**p, "weakest": ""}, "--weakest"), ("stills", p, "comes after shots")):
            try: record(d, g, **k); raise AssertionError(want)
            except ValueError as e: assert want in str(e), e
    print("PASS greenlight.py selfcheck")

if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    if "--selfcheck" in sys.argv: selfcheck(); sys.exit()
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); s = a.add_subparsers(dest="cmd", required=True)
    for c in ("ask", "record", "check"): q = s.add_parser(c); q.add_argument("film"); q.add_argument("--gate", choices=ORDER, required=True); c == "record" and [q.add_argument("--by", choices=("producer", "user"), required=True), q.add_argument("--verdict", choices=("pass", "redo"), required=True), *(q.add_argument("--" + n) for n in ("why", "weakest", "said"))]
    a = a.parse_args(); d = Path(a.film)
    try:
        if a.cmd == "ask": print(ask(d, a.gate)); sys.exit()
        if a.cmd == "record": record(d, a.gate, a.by, a.verdict, a.why, a.weakest, a.said); print(f"recorded: {a.gate}, {a.by}, {a.verdict}")
        e = check(d, a.gate); print(e[0] if e else f"gate {a.gate} is open" if (d / "brief.md").is_file() else "an older film (no brief.md): no gates"); sys.exit(3 if e and a.cmd == "check" else 0)
    except ValueError as x: print("FAIL", x); sys.exit(3 if a.cmd == "check" or "is closed" in str(x) else 1)
