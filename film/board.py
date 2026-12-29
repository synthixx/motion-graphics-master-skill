#!/usr/bin/env python3
"""board.py: the storyboard, drawn by the film itself.

  python board.py <film>               storyboard.png: every shot as its first, its middle and its last picture, with seconds, camera, sound and what it means
  python board.py <film> --shot S4     only the shots that show this card
  python board.py <film> --thumbs      out/thumbs.png: the hook, the turn and the ending in three compositions each, small and grey. Choose before you build
  python board.py <film> --animatic    out/animatic.mp4: the same pictures at their real times, with the sound if there is any

It reads spec.md and draws film.mjs, so there is nothing to draw twice: block the film out first (true sizes, places and camera, plain bodies), then finish that.
The moments come from `marks` of film.mjs. --thumbs needs a film.mjs that knows `film.option` 1 and 2: another camera or another arrangement for these three.
"""
import argparse, html, json, re, subprocess, sys, tempfile
from pathlib import Path
HERE = Path(__file__).resolve().parent; FONT = (HERE.parent / "assets/fonts/Geist-VF.ttf").as_uri(); sys.path.insert(0, str(HERE.parent / "scripts")); import spec_check

def node(*a):
    r = subprocess.run(["node", str(HERE / "render.mjs"), *map(str, a)], capture_output=True, text=True, encoding="utf-8")
    if r.returncode: raise ValueError(r.stderr.strip() or r.stdout.strip())
def shots(text):
    """[{name, a, b, Says, Cards, Means, Camera, sounds}] of a spec"""
    out = []
    for s in re.split(r"^### ", text, flags=re.M)[1:]:
        if not (m := re.match(r"([\d.]+)-([\d.]+) · (.+)", s)): continue
        f = {k: " ".join(v[1].split()) if (v := re.search(rf"^- {k}:{spec_check.VALUE}", s, re.M)) else "" for k in ("Says", "Cards", "Means", "Camera")}
        out.append({**f, "name": m[3].strip(), "a": float(m[1]), "b": float(m[2]), "sounds": list(dict.fromkeys(x.strip() for x in re.findall(r"sound:\s*([^·\n]+)", s) if x.strip() != "none"))})
    if not out: raise ValueError("spec.md has no shots yet: `### 0.00-1.50 · Name`")
    return out
def marks(d): return sorted(float(x) for x in re.findall(r"(?<![\w.])\d*\.?\d+", re.sub(r"\[\s*([\d.]+)\s*,[^\]]*\]", r"\1", m[1]))) if (m := re.search(r"\bmarks:\s*\[((?:[^\[\]]|\[[^\]]*\])*)\]", (d / "film.mjs").read_text(encoding="utf-8"))) else []
def moments(s, all_marks):
    """up to three seconds of a shot: how it begins, what happens, how it ends"""
    m = [t for t in all_marks if s["a"] <= t < s["b"]]; m = m if len(m) > 2 else sorted({round(s["a"] + (s["b"] - s["a"]) * k, 2) for k in (.12, .5, .88)}); return [m[0], m[len(m) // 2], m[-1]]
def draw(d, times, to, scale, *more):
    """film pictures at these seconds; the file of each"""
    todo = list(dict.fromkeys(times)); node(d, "--into", to, "--scale", scale, *more, *(x for t in todo for x in ("--still", f"{t:.3f}"))); return {t: to / f"still_{t:.2f}.jpg" for t in todo}
def page(d, name, body, width=1800):
    f = d / f".{name}.html"; f.write_text(f"""<!doctype html><meta charset="utf-8"><style>@font-face{{font-family:Geist;src:url({FONT});font-weight:100 900}}*{{box-sizing:border-box}}body{{margin:0;padding:48px;width:{width}px;background:#fff;color:#17171B;font:500 19px/1.4 Geist,system-ui}}
main{{display:grid;grid-template-columns:1fr 1fr;gap:56px 48px}}h2{{margin:0 0 14px;font-size:27px;letter-spacing:-.02em}}h2 span{{color:#566171;font-weight:500;margin-left:10px;font-size:19px}}.p{{display:grid;grid-template-columns:repeat(3,1fr);gap:10px}}.p img{{width:100%;display:block;border-radius:6px}}
p{{margin:12px 0 0}}small{{display:block;color:#566171;font-size:17px}}b{{font-weight:600}}</style>{body}""", encoding="utf-8")
    try: node(d, "--page", f)
    finally: f.unlink()
    out = d / f".{name}.png"; return out

def board(d, only=None):
    S = shots(spec_check.read(d / "spec.md")); keep = [s for s in S if not only or re.search(rf"\b{only}\b", s["Cards"])]
    if not keep: raise ValueError(f"no shot of spec.md shows {only}")
    M = marks(d); wide = re.search(r"(\d{3,4})x(\d{3,4})", spec_check.read(d / "spec.md")); w = int(wide[1]) if wide else 1080
    with tempfile.TemporaryDirectory() as t:
        P = draw(d, [x for s in keep for x in moments(s, M)], Path(t), round(420 / w, 3)); e = html.escape
        body = "<main>" + "".join(f"<section><h2>{e(s['Cards'] or s['name'])} · {e(s['name'])}<span>{s['a']:g}-{s['b']:g} s</span></h2><div class=p>" + "".join(f"<div><img src='{P[x].as_uri()}'><small>{x:.2f} s</small></div>" for x in moments(s, M)) +
            f"</div><p><b>{e(s['Means'])}</b></p><p>{'“' + e(s['Says']) + '”' if s['Says'].lower() not in ('', 'none') else 'nothing is said'}</p><small>camera: {e(s['Camera'])}</small><small>sound: {e(', '.join(s['sounds']) or 'none')}</small></section>" for s in keep) + "</main>"
        out = page(d, "board", body)
    to = d / (f"out/board_{only}.png" if only else "storyboard.png"); to.parent.mkdir(exist_ok=True); out.replace(to); return to
def thumbs(d):
    """three compositions of the three pictures that decide: grey and small, because only the arrangement counts here"""
    if "film.option" not in (src := (d / "film.mjs").read_text(encoding="utf-8")) and "film?.option" not in src: raise ValueError("film.mjs does not read `film.option`: give the hook, the turn and the ending two more arrangements, for option 1 and 2")
    S = shots(spec_check.read(d / "spec.md")); M = marks(d); pick = [S[0], S[len(S) // 2] if len(S) < 5 else S[-2], S[-1]]; at = [moments(s, M)[1] for s in pick]; rows = []
    with tempfile.TemporaryDirectory() as t:
        for n in range(3): p = Path(t) / str(n); p.mkdir(); rows.append(draw(d, at, p, .2, "--option", n))
        body = "<style>main{grid-template-columns:repeat(3,1fr);gap:40px}.p img{filter:grayscale(1) contrast(1.15)}</style><main>" + "".join(f"<section><h2>{html.escape(s['name'])}<span>{x:g} s</span></h2><div class=p>" + "".join(f"<div><img src='{r[x].as_uri()}'><small>{'ABC'[n]}</small></div>" for n, r in enumerate(rows)) + "</div></section>" for s, x in zip(pick, at)) + "</main>"
        out = page(d, "thumbs", body)
    to = d / "out/thumbs.png"; out.replace(to); return to
def animatic(d):
    """each mark stands until the next one: the rhythm shows before anything moves"""
    end = shots(spec_check.read(d / "spec.md"))[-1]["b"]; M = [t for t in marks(d) if t < end]
    if not M: raise ValueError("film.mjs has no `marks`: the seconds of its pictures")
    wav = d / "out/mix.wav"; out = d / "out/animatic.mp4"
    with tempfile.TemporaryDirectory() as t:
        P = draw(d, M, Path(t), .4); cuts = [0., *M[1:], end]; f = Path(t) / "list.txt"; f.write_text("".join(f"file '{P[m].as_posix()}'\nduration {b - a:.3f}\n" for m, a, b in zip(M, cuts, cuts[1:])) + f"file '{P[M[-1]].as_posix()}'\n", encoding="utf-8")
        r = subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(f), *(["-i", str(wav)] if wav.exists() else []), "-vf", "fps=30,scale=trunc(iw/2)*2:-2,format=yuv420p", "-t", str(end), "-c:v", "libx264", "-crf", "20", *(["-c:a", "aac"] if wav.exists() else []), str(out)], capture_output=True, text=True)
        if r.returncode: raise ValueError(r.stderr)
    if not wav.exists(): print("SILENT: no out/mix.wav yet (film/mix.py)")
    return out

if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8"); a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); a.add_argument("film"); g = a.add_mutually_exclusive_group(); g.add_argument("--shot"); g.add_argument("--thumbs", action="store_true"); g.add_argument("--animatic", action="store_true"); a = a.parse_args(); d = Path(a.film).resolve()
    try: print(thumbs(d) if a.thumbs else animatic(d) if a.animatic else board(d, a.shot))
    except ValueError as e: print("FAIL", e); sys.exit(1)
