#!/usr/bin/env python3
"""score.py: no reference from the user? Take the rhythm of a measured professional film, never its pictures.

  python score.py pick <film>                     three scores that fit this film's length and subject
  python score.py take <film> <id> [--with <id>]  writes <film>/score.md: the beats, scaled to this film's length; --with: the handoffs and grounds of a second one
  python score.py take <film> <video.mp4>         the user's own reference: it is measured and its beats are left for you to name
  python score.py compare <film> [video.mp4]      out/draft.mp4 (or film.mp4) against all measured films: what is flatter, slower, emptier, and at which second
  python score.py --selfcheck
Data: references/scores.json, numbers and mechanisms of real product films, measured at 10 frames a second in December 2026: no names, no pictures.
Needs ffmpeg and numpy. It measures rhythm, never beauty.
"""
import argparse, json, re, subprocess, sys
from pathlib import Path
DATA = Path(__file__).resolve().parents[1] / "references" / "scores.json"
N, FPS, SR = 48, 10, 8000

def load(): return json.loads(DATA.read_text(encoding="utf-8"))

def raw(*a): return subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", *a], capture_output=True, check=True).stdout

def measure(video):
    """cuts, energy and sound of a video, half a second for each digit (0 nothing, 9 everything)"""
    import numpy as np      # neighbor: the measured films were read in Chrome, which shrinks without averaging; with bilinear every digit comes out one too low
    f = np.frombuffer(raw("-i", str(video), "-vf", f"fps={FPS},scale={N}:{N}:flags=neighbor,format=rgb24", "-f", "rawvideo", "-"), np.uint8).reshape(-1, N, N, 3).astype(np.float32)
    if len(f) < 10: raise ValueError(f"{video} is shorter than a second")
    d = np.abs(np.diff(f, axis=0)).mean(3); m = np.concatenate([[0], d.mean((1, 2))]); area = np.concatenate([[0], (d > 10).mean((1, 2))])
    cuts = [i / FPS for i in range(1, len(m)) if m[i] > 12 and m[i] > 3 * sorted([*m[max(0, i - 3):i], *m[i + 1:i + 4]])[len([*m[max(0, i - 3):i], *m[i + 1:i + 4]]) // 2] + 3]
    motion = "".join(str(min(9, round(2 * float(np.sqrt(m[i:i + 5].mean()))))) for i in range(0, len(m), 5))
    s = {"len": round(len(m) / FPS, 1), "cuts": cuts, "motion": motion, "still": round(float((m[1:] < .35).mean()), 2), "area": round(float(area.mean()), 2)}
    try: x = np.frombuffer(raw("-i", str(video), "-vn", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"), np.float32)
    except subprocess.CalledProcessError: x = np.zeros(0, np.float32)
    h = SR // 50
    if len(x) < SR * 4: return {**s, "sound": "", "drop": None, "sync": None}
    e = np.sqrt((x[:len(x) // h * h].reshape(-1, h) ** 2).mean(1)); X = np.fft.rfft(x); X[np.fft.rfftfreq(len(x), 1 / SR) > 140] = 0
    lo = np.sqrt((np.fft.irfft(X, len(x))[:len(x) // h * h].reshape(-1, h) ** 2).mean(1)); hits = []
    for i in range(5, len(e) - 1):
        p = e[i - 5:i - 1].max()
        if e[i] - p > .04 and e[i] > 1.6 * p and (not hits or i - hits[-1] > 5): hits.append(i)
    rise = [(lo[i:i + 75].mean() - lo[i - 75:i].mean(), i / 50) for i in range(75, len(lo) - 75, 5)]; best = max(rise, default=(0, 0))
    return {**s, "sound": "".join(str(min(9, round(9 * float(e[i:i + 25].mean() / (e.max() * .6 + 1e-9))))) for i in range(0, len(e), 25)),
            "drop": round(best[1], 1) if best[0] > .03 else None, "sync": round(sum(any(abs(t / 50 - c) <= .12 for t in hits) for c in cuts) / len(cuts), 2) if cuts else None}

def facts(s):
    """what can be compared between films of different length"""
    q = [int(c) for c in s["motion"]]; run = best = at = 0
    for i, c in enumerate(q[:-2]):      # the last second may rest
        run = run + 1 if c <= 1 else 0
        if run > best: best, at = run, i - run + 1
    calm = sum(q) / len(q)
    return {"area": s["area"], "still": s["still"], "peaks": round(sum(c >= 6 for c in q) / len(q), 2), "swing": round((sum((c - calm) ** 2 for c in q) / len(q)) ** .5, 2), "rest": best / 2, "rest_at": at / 2}

def film_length(d):
    t = (d / "brief.md").read_text(encoding="utf-8") if (d / "brief.md").is_file() else ""; m = re.search(r"^- Length:\s*([\d.]+)", t, re.M); return (float(m[1]) if m else 15.), t

def used(d):
    """scores of the films next door: not the same rhythm again"""
    return [m[1] for f in sorted(d.parent.glob("*/score.md"), key=lambda f: f.stat().st_mtime) if f.parent != d and (m := re.search(r"^- Score: (\S+)", f.read_text(encoding="utf-8"), re.M))]

def pick(d, k=3):
    long, brief = film_length(d); old = used(d)[-4:]; words = set(re.findall(r"[a-z]{3,}", brief.lower()))
    if (d / "script.txt").is_file(): words |= set(re.findall(r"[a-z]{3,}", (d / "script.txt").read_text(encoding="utf-8").lower()))
    cost = lambda s: abs(s["len"] - long) / long - .35 * len(words & set(s["fits"].split())) + 2 * (s["id"] in old)
    return sorted((s for s in load()["scores"] if s.get("beats")), key=cost)[:k]

def table(s, k): return "\n".join(f"| {a * k:.1f}-{b * k:.1f} | {what} | |" for a, b, what in s["beats"])

def take(d, name, other=None):
    long, _ = film_length(d); all_ = {s["id"]: s for s in load()["scores"]}
    if name in all_: s = all_[name]
    elif Path(name).is_file():
        s = measure(name); t = [0, *s["cuts"], s["len"]]; t = [a for i, a in enumerate(t) if not i or a - t[i - 1] >= .4]
        s = {**s, "id": Path(name).stem.replace(" ", "-"), "why": "the user's own reference", "beats": [[a, b, "<look at these seconds: what moves, what causes it, how it hands over>"] for a, b in zip(t, t[1:])]}
    else: raise ValueError(f"no score and no video is called {name}: {', '.join(x for x in all_ if all_[x].get('beats'))}")
    if other and other not in all_: raise ValueError(f"no score is called {other}")
    k = long / s["len"]; o = all_.get(other) if other else None; drop = f"{s['drop'] * k:.1f} s" if s.get("drop") else "none: a steady bed"
    text = f"""# Score
- Score: {s['id']} ({s['why']})
- Length: {s['len']:g} s there, {long:g} s here, times x{k:.2f}
- Energy, a digit for each {.5 * k:.2f} s: `{s['motion']}`
- Sound, a digit for each {.5 * k:.2f} s: `{s.get('sound') or 'none'}`
- Biggest lift of the music: {drop}. The largest change of the picture stands on it
{f"- Second: {o['id']} ({o['why']}). Only its handoffs and grounds: " + "; ".join(b[2] for b in o['beats']) if o else "- Second: none"}
- Changed: <the three things that are different from both: object, ground, direction>

Fill the last column with things of THIS film. A beat may be moved to a word or a beat of the music, two may become one; the climb and the rests stay.

| Seconds | What happens there | What it is here |
|---|---|---|
{table(s, k)}
"""
    (d / "score.md").write_text(text, encoding="utf-8"); return text

def open_rows(d):
    """rows of score.md that nobody has filled in yet"""
    t = (d / "score.md").read_text(encoding="utf-8"); rows = [r for r in re.findall(r"^\| [\d.]+-[\d.]+ \|.*$", t, re.M)]
    return [f"score.md, {r.split('|')[1].strip()} s: the last column is empty: what is it in this film?" for r in rows if len(r.strip().strip("|").split("|")) < 3 or len(r.strip().strip("|").split("|")[2].strip()) < 8] + (["score.md: `- Changed:` is open: object, ground and direction must differ from the measured film"] if re.search(r"^- Changed:\s*(<|$)", t, re.M) else [])

def spread(key):
    v = sorted(facts(s)[key] for s in load()["scores"] if s["len"] <= 60 and not s.get("odd")); return v[len(v) // 4], v[len(v) // 2], v[3 * len(v) // 4]

SAY = {"area": ("the part of the frame that moves", "too small or too quiet: go closer, let the camera travel, let the ground take part", "too much at once: hold the ground still while the one thing moves"),
       "peaks": ("share of strong half-seconds", "no big moment: one flight, one change of colour, one thing that comes at the lens", "restless: strong all the time, so nothing is strong. Calm the seconds before the big moment"),
       "swing": ("difference between calm and strong", "everything has the same strength. Make the calm calmer and the climb higher", "")}
def loud_calm(ours, taken):
    """half-seconds where the taken score is calm (a third of its strongest or less) and ours is strong; both lines run over the whole film"""
    top = max(map(int, taken)); return [i / 2 for i, c in enumerate(ours) if int(taken[min(len(taken) - 1, int((i + .5) * len(taken) / len(ours)))]) * 3 <= top and int(c) >= 6]

def compare(video, d=None):
    s = measure(video); f = facts(s); out = [f"{Path(video).name}: {s['len']:g} s, {len(s['cuts'])} hard cuts", f"energy {s['motion']}", f"sound  {s['sound'] or 'none'}"]; weak = 0
    m = re.search(r"^- Energy[^`\n]*`(\d+)`", (d / "score.md").read_text(encoding="utf-8"), re.M) if d and (d / "score.md").is_file() else None
    if m:
        loud = loud_calm(s["motion"], m[1]); weak += len(loud) > 2; n = len(s["motion"])
        out += ["taken  " + "".join(m[1][min(len(m[1]) - 1, int((i + .5) * len(m[1]) / n))] for i in range(n)), f"{'LOOK' if len(loud) > 2 else 'ok  '} calm where the taken score is calm" + (f": strong at {', '.join(f'{x:g}' for x in loud)} s. Calm them, or say in score.md why the beat moved" if len(loud) > 2 else "")]
    for k, (name, little, much) in SAY.items():
        lo, mid, hi = spread(k); cure = little if f[k] < lo else much if f[k] > hi else ""; weak += bool(cure)
        out.append(f"{'LOOK' if cure else 'ok  '} {name}: {f[k]:g}, measured films {lo:g} to {hi:g}" + (", more than most, which is no fault" if f[k] > hi and not much else "") + (f". {cure}" if cure else ""))
    lo, mid, hi = spread("rest"); long = f["rest"] > max(hi, 1); weak += long
    out.append(f"{'LOOK' if long else 'ok  '} longest rest: {f['rest']:g} s at {f['rest_at']:g} s, measured films up to {hi:g} s" + (". Something has to happen there, or cut it" if long else ""))
    if s["drop"]:
        q = s["motion"]; i = int(s["drop"] * 2); near = max(q[max(0, i - 1):i + 2] or "0"); low = int(near) < max(int(c) for c in q) - 2; weak += low
        out.append(f"{'LOOK' if low else 'ok  '} the music lifts at {s['drop']:g} s, the picture there has strength {near} of {max(q)}" + (". Put the biggest change on the lift" if low else ""))
    return out + [f"{weak} to look at. This is rhythm only, a hint and no verdict: a quiet film may be quiet on purpose."]

def selfcheck():
    import tempfile
    for s in load()["scores"]:
        assert s["len"] > 0 and re.fullmatch(r"\d+", s["motion"]), s["id"]
        for a, b in zip(s.get("beats", []), s.get("beats", [])[1:]): assert a[1] <= b[0] + .05 and a[0] < a[1], (s["id"], a)
    assert loud_calm("9199", "1199") == [0.0] and loud_calm("1199", "1199") == []
    with tempfile.TemporaryDirectory() as t:
        d = Path(t) / "film"; d.mkdir(); (d / "brief.md").write_text("- Length: 20 s\n", encoding="utf-8"); first = pick(d)[0]
        text = take(d, first["id"]); assert f"-{first['beats'][-1][1] * 20 / first['len']:.1f} |" in text and open_rows(d), text
        filled = re.sub(r"\| \|$", "| the kettle tips over |", text, flags=re.M).replace("- Changed: <", "- Changed: kettle, <"); (d / "score.md").write_text(filled, encoding="utf-8"); assert not open_rows(d), open_rows(d)
        e = Path(t) / "next"; e.mkdir(); (e / "brief.md").write_text("- Length: 20 s\n", encoding="utf-8"); assert first["id"] != pick(e)[0]["id"], "the film next door has this rhythm"
        v = Path(t) / "v.mp4"; subprocess.run(["ffmpeg", "-loglevel", "error", "-f", "lavfi", "-i", "color=red:s=96x96:d=3", "-f", "lavfi", "-i", "color=blue:s=96x96:d=3", "-filter_complex", "[0][1]concat=n=2:v=1", "-r", "30", "-pix_fmt", "yuv420p", str(v)], check=True)
        m = measure(v); assert m["cuts"] in ([3.0], [2.9], [3.1]) and m["still"] > .9, m
        assert any(x.startswith("LOOK") for x in compare(v)); take(d, str(v)); assert (d / "score.md").read_text(encoding="utf-8").count("look at these seconds") == 2
    print("selfcheck ok")

if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    if "--selfcheck" in sys.argv: selfcheck(); sys.exit()
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); s = p.add_subparsers(dest="cmd", required=True)
    q = s.add_parser("pick"); q.add_argument("film"); q = s.add_parser("take"); q.add_argument("film"); q.add_argument("id"); q.add_argument("--with", dest="other"); q = s.add_parser("compare"); q.add_argument("film"); q.add_argument("video", nargs="?")
    a = p.parse_args(); d = Path(a.film).resolve()
    try:
        if a.cmd == "pick":
            for x in pick(d): print(f"{x['id']}  {x['len']:g} s, {len(x['cuts'])} hard cuts · {x['why']}\n  energy {x['motion']}\n" + "\n".join(f"  {b[0]:g}-{b[1]:g}  {b[2]}" for b in x["beats"]) + "\n")
            print(f"Take the one whose climb fits your story: python {Path(__file__).as_posix()} take {a.film} <id> --with <another id>")
        elif a.cmd == "take": print(take(d, a.id, a.other))
        else:
            v = Path(a.video) if a.video else next((d / "out" / n for n in ("draft.mp4", "film.mp4") if (d / "out" / n).is_file()), None)
            if not v: raise ValueError(f"no {d / 'out/draft.mp4'} yet: render a small draft first")
            print("\n".join(compare(v, d)))
    except (ValueError, FileNotFoundError, subprocess.CalledProcessError) as e: sys.exit(f"score.py: {e}")
