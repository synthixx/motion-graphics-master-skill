#!/usr/bin/env python3
"""design_check.py: does the interface that was built keep to the film's design.json? Chrome measures it, this file judges.

  python design_check.py <film>          measures every interface of ui.js at the marks of film.mjs, then PASS or FAIL with file, element, value
  python design_check.py --selfcheck

FAIL: a text size outside the scale, a gap off the unit, a colour, typeface, weight or radius that is not listed, contrast under 4.5:1, text cut off.
NOTE: text on glass (its ground moves: look at the still). Not measured: words that film.mjs draws itself, and anything beyond the marks.
A row of digits that rolls behind a window is cut off on purpose: mark the window with data-rolls.
"""
import argparse, json, re, subprocess, sys
from pathlib import Path
RENDER = Path(__file__).resolve().parents[1] / "film/render.mjs"
NEED = {"idea": "the idea in one sentence", "colour": '{"ink": {"hex": "#17171B", "job": "words"}}', "type": '{"face": "Geist", "weights": [500, 600], "scale": [22, 34, 52]}, at most five sizes', "space": "the unit every gap is a multiple of, such as 4", "radius": '{"rule": "...", "px": [14, 999]}', "material": "what things are made of", "light": "where it comes from", "motion": "how long things take"}

rgb = lambda h: [int(h[i:i + 2], 16) for i in (1, 3, 5)]
def over(top, under): return [t * top[3] + u * (1 - top[3]) for t, u in zip(top, under)]
def bright(c):
    r, g, b = (x / 3294.6 if x <= 10.3 else ((x / 255 + .055) / 1.055) ** 2.4 for x in c[:3]); return .2126 * r + .7152 * g + .0722 * b
def contrast(a, b):
    x, y = sorted((bright(a), bright(b)), reverse=True); return (x + .05) / (y + .05)
hexa = lambda c: "#" + "".join(f"{round(x):02X}" for x in c[:3])

def judge(design, seen):
    """seen: what render.mjs --design measured. One message for each file, element and fault"""
    if missing := [k for k in NEED if not design.get(k)]: return [f"design.json: `{k}` is missing: {NEED[k]}" for k in missing], []
    colours = {k: rgb(v["hex"]) for k, v in design["colour"].items()}; err, note = {}, {}; T, unit = design["type"], design["space"]; radii = design["radius"]["px"]
    if len(T["scale"]) > 5: err["scale"] = f"design.json: {len(T['scale'])} text sizes; five are enough for one film"
    known = lambda c: any(max(abs(x - y) for x, y in zip(c, k)) <= 2 for k in colours.values())
    for o in seen:
        who = f"{o['src']} {o['el']}"; say = lambda k, m: err.setdefault((o["src"], o["el"], k), f"{who}: {m}")
        for k, v in o["gaps"].items():
            if abs(v / unit - round(v / unit)) * unit > .1: say(k, f"{re.sub('([A-Z])', lambda m: '-' + m[1].lower(), k)} {v:g} px is not a multiple of {unit}")
        for k in ("bg", "border"):
            if o.get(k) and o[k][3] and not known(o[k]): say(k, f"{'background' if k == 'bg' else 'border'} {hexa(o[k])} is not in design.json")
        r = float(re.match(r"[\d.]+", o["radius"])[0]) if o["radius"] else 0; share = o["radius"].endswith("%")
        if r and not share and r not in radii and r < min(o["size"]) / 2: say("radius", f"radius {r:g} px is not one of {radii}")
        if "text" not in o: continue
        t = f'"{o["text"]}"'
        if o["font"] not in T["scale"]: say("font", f"{t} is {o['font']:g} px; the scale is {T['scale']}")
        if o["weight"] not in T["weights"]: say("weight", f"{t} has weight {o['weight']}; listed are {T['weights']}")
        if o["face"] != T["face"]: say("face", f"{t} is set in {o['face']}, not in {T['face']}")
        if not known(o["color"]): say("color", f"{t} has the colour {hexa(o['color'])}, which is not in design.json")
        if o["cut"]: say("cut", f"{t} is cut off")
        ground, solid = colours.get("ground", [255, 255, 255]), False
        for c in o["behind"]: ground = over(c, ground); solid = solid or c[3] > .99
        if (c := contrast(over(o["color"], ground), ground)) < 4.5: say("contrast", f"{t} has a contrast of {c:.1f}:1, under 4.5:1")
        elif not solid: note.setdefault((o["src"], o["el"]), f"{who}: {t} stands on glass; {c:.1f}:1 on the ground colour, look at the still")
    return list(err.values()), list(note.values())

def selfcheck():
    d = dict(idea="x", colour=dict(ground=dict(hex="#FFFFFF"), ink=dict(hex="#111111")), type=dict(face="Geist", weights=[500], scale=[20, 40]), space=4, radius=dict(px=[8]), material="x", light="x", motion="x")
    o = dict(src="/ui/a.html", el="p", gaps={"paddingLeft": 8}, radius="8px", size=[200, 60], bg=[0, 0, 0, 0], border=None, text="Yes", font=20, weight=500, face="Geist", color=[17, 17, 17, 1], cut=False, behind=[[255, 255, 255, 1]])
    assert judge(d, [o]) == ([], []), judge(d, [o])
    for bad, want in ((dict(font=21), "21 px"), (dict(gaps={"paddingLeft": 7}), "padding-left 7"), (dict(color=[200, 200, 200, 1]), "#C8C8C8"), (dict(cut=True), "cut off"), (dict(radius="9px"), "radius 9"), (dict(face="Arial"), "Arial"), (dict(behind=[[17, 17, 17, 1]]), "contrast of 1.0")):
        assert any(want in e for e in judge(d, [{**o, **bad}])[0]), want
    assert "glass" in judge(d, [{**o, "behind": [[255, 255, 255, .5]]}])[1][0] and "`space`" in judge({**d, "space": 0}, [])[0][0]
    print("PASS design_check.py selfcheck")

if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8"); a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); a.add_argument("film", nargs="?"); a.add_argument("--selfcheck", action="store_true"); a = a.parse_args()
    if a.selfcheck: selfcheck(); sys.exit()
    if not a.film: sys.exit(__doc__)
    d = Path(a.film).resolve(); f = d / "design.json"
    if not f.is_file(): sys.exit(f"FAIL {f} is missing: idea, colour, type, space, radius, material, light, motion")
    try: design = json.loads(f.read_text(encoding="utf-8-sig"))
    except ValueError as e: sys.exit(f"FAIL {f} cannot be read: {e}")
    r = subprocess.run(["node", str(RENDER), str(d), "--design"], capture_output=True, text=True, encoding="utf-8")
    if r.returncode: sys.exit(f"FAIL the film could not be measured:\n{r.stderr.strip()}")
    seen = json.loads((d / "out/ui.json").read_text(encoding="utf-8")); err, note = judge(design, seen)
    for x in note: print("note", x)
    for x in err: print("FAIL", x)
    print("NOT RUN: this film shows no interface of ui.js" if not seen else f"{'FAIL' if err else 'PASS'} {len({o['src'] for o in seen})} interfaces, {len(err)} to fix"); sys.exit(bool(err))
