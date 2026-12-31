#!/usr/bin/env python3
"""ideas.py: deal a fresh motion idea for a film: one optional carrier object handed from shot to shot, a camera that changes
direction every shot, beats for every shot and a look (linked-film continuity only; use when a carrier chain serves the story).
usage: python ideas.py [--shots 6] [--seed N] [--look "dark neon"] [--deals 3]
       python ideas.py --worlds 3 --material "invoices, a receipt printer" [-p <film>]     style worlds, compared with your last three films
       python ideas.py --count 6        how many different films the vocabulary can deal for 6 shots (lower bound)
       python ideas.py --selfcheck
A deal is a starting point, not a plan: keep what fits the story, swap what does not, then write plan.md
(`- Handoff:` / `- Camera:` lines paste straight in). A user's visual prompt beats any deal (--look keeps theirs). For episodic continuity, skip this carrier-chain generator and design each scene from the brief.
Rules every deal obeys: the next shot starts from the object the last one ended on; no transform or camera move twice
in a row; never the same camera axis twice in a row; sideways pans ≤ 35 % of the shots (depth_check: not a scroll).
A world is six choices: ground, material, type, camera, law of motion, sound. The eight here all sit in the
house look and differ in idea; bend or cross them, or make a ninth from the subject itself. Craft worlds (paper, clay …): references/design-styles.md. A likeness to the last films (`memory.py style`) is a note, never a refusal.
"""
import argparse
import random
import sys
from pathlib import Path

import memory

SHAPES = ["dot", "line", "pill", "card", "ring", "square tile", "underline", "cursor", "letter", "number",
          "logo mark", "bar", "circle mask", "frame border", "light beam", "shadow", "check mark", "arrow",
          "speech bubble", "toggle knob"]
TRANSFORMS = ["stretches into", "folds open into", "splits into a row of", "rolls into", "pours into",
              "draws itself as", "masks open to reveal", "flips over into", "inflates into", "snaps into a grid of",
              "spins and lands as", "melts into", "is pulled on a thread into", "clips through to",
              "shrinks and docks into", "is zoomed through into"]
# move -> axis; the camera never repeats an axis in a row, x = sideways (the scroll look when overused)
CAMERA = {"push in": "z", "pull out": "z", "zoom through a portal": "z", "pan left": "x", "pan right": "x",
          "whip right": "x", "crane up": "y", "crane down": "y", "drop with the object": "y", "roll 8 degrees": "r",
          "orbit tilt (3D)": "r", "follow the carrier": "f"}
BEATS = ["snap", "count-up", "tick", "type one word", "stamp", "highlight sweep", "spring overshoot", "toggle flip",
         "badge pop", "line draw", "cards shuffle", "light sweep", "pin drop", "strike-through"]
LOOKS = ["white sheets on a near-white glow", "white UI on a faint dot grid", "frosted glass over a blurred wallpaper",
         "one app window leaning in soft light", "huge clean type with interface inside the sentence", "macro of a real screen, thin and sharp",
         "one icon that keeps changing its job", "real app chrome over a defocused photo", "clean charts that build on the beat",
         "a phone as the only stage", "thin accent lines joining real panels", "bold Swiss grid"]
MAX_PAN = 0.35
WORLDS = {name: dict(zip(memory.SIX, six)) for name, six in {
    "Sentence that works": ("corners: two soft lights of one hue", "a real button, field or toggle set inside the words", "clean sans, very large, medium weight",
                            "stays wide, then into the button", "words land out of a short blur, the control opens into the next scene", "key taps, one click, a soft answer"),
    "Leaning windows": ("beam: slanted light", "white app windows with thin edges and a tinted shadow", "the app's own sans",
                        "drifts past the windows, pushes into the one in use", "sheets lean in space and settle flat", "air, a latch, trackpad clicks"),
    "Macro of the product": ("halo: light behind the subject", "one control drawn large enough to touch", "few words, small, beside the control",
                             "macro, millimetres at a time, then one long pull back", "a press causes the next thing", "switches, a glassy tick, room air"),
    "One icon, many jobs": ("dots, lit where the icon stands", "a single tile that changes shape and content", "one short word at a time",
                            "locked on the icon while the world changes", "each change is a spring whose front edge runs ahead", "pops, clicks, a rising two-note answer"),
    "Desk of notifications": ("horizon: light from below", "real notices, chips and rows", "interface text, true names and times",
                              "from above, sliding between the layers", "things arrive uneven, stack, then clear in one sweep", "phone buzz on wood, paper-thin ticks, one sweep"),
    "Living numbers": ("grid, fading out from the light", "charts, scales and counters as white sheets", "one number fills the width",
                       "rides the pen of the chart", "bars run and stop dead on the value", "mechanical counter, a soft thud"),
    "Route through the app": ("dots, moving under a long path", "screens joined by one accent line", "labels at each stop",
                              "follows late, rests at the last stop", "every place answers as the line passes", "ticks that climb, a door latch at the end"),
    "Hand on glass": ("corners, warm and cool", "a true phone screen and a finger", "the phone's own type",
                      "over the shoulder, dips when the screen takes weight", "drag, throw and catch; nothing moves without the finger", "skin on glass, haptic ticks, one chime")}.items()}


def axis(move):
    return CAMERA[move]


def deal(shots=6, seed=None, look=None):
    rng = random.Random(seed)
    shape = rng.choice(SHAPES)
    out, pans, prev_t, prev_c = [], 0, None, None
    for i in range(shots):
        to = rng.choice([s for s in SHAPES if s != shape])
        t = rng.choice([x for x in TRANSFORMS if x != prev_t])
        ok = [m for m in CAMERA if m != prev_c and (prev_c is None or axis(m) != axis(prev_c))
              and not (axis(m) == "x" and pans + 1 > MAX_PAN * shots)]
        c = rng.choice(ok)
        pans += axis(c) == "x"
        out.append({"from": shape, "transform": t, "to": to, "camera": c, "beats": rng.sample(BEATS, 2)})
        shape, prev_t, prev_c = to, t, c
    return {"seed": seed, "look": look or rng.choice(LOOKS), "shots": out}


def deal_worlds(n=3, seed=None, material=None):
    """n candidates, no two built on the same world. Every second one is crossed: law of motion and sound come from another world.
    `material` = the subject's own, it replaces the world's"""
    rng = random.Random(seed)
    names = rng.sample(sorted(WORLDS), min(n, len(WORLDS)))
    out = []
    for i, a in enumerate(names):
        b = rng.choice([x for x in WORLDS if x != a]) if i % 2 else a
        out.append((a if a == b else f"{a} x {b}",
                    {**WORLDS[a], "material": material or WORLDS[a]["material"], "motion": WORLDS[b]["motion"], "sound": WORLDS[b]["sound"]}))
    return out


def world_markdown(name, six, films=()):
    return "\n".join([f"{name}", "- World: " + "; ".join(six.values())] + [
        f"note: like your film '{f}' in {', '.join(same)}. Change some of them, unless it is a series" for f, same in memory.alike(films, six)])


def count(shots):
    """lower bound on distinct deals: looks x start shape x next shapes x transforms (cameras and beats ignored)"""
    return len(LOOKS) * len(SHAPES) * (len(SHAPES) - 1) ** shots * len(TRANSFORMS) * (len(TRANSFORMS) - 1) ** (shots - 1)


def noun(transform, shape):
    if transform.endswith(" of"):
        return shape + ("es" if shape.endswith("sh") else "s")
    return ("an " if shape[0] in "aeiou" else "a ") + shape


def markdown(film):
    lines = [f"Look: {film['look']} · seed {film['seed']}"]
    for i, s in enumerate(film["shots"], 1):
        lines += [f"### Shot {i}", f"- Handoff: the {s['from']} {s['transform']} {noun(s['transform'], s['to'])}",
                  f"- Camera: {s['camera']}", f"- Beats: {' · '.join(s['beats'])}"]
    return "\n".join(lines)


def selfcheck():
    f = deal(10, seed=0)
    assert all(b["from"] == a["to"] for a, b in zip(f["shots"], f["shots"][1:]))
    assert sum(axis(s["camera"]) == "x" for s in f["shots"]) <= 3
    assert noun("splits into a row of", "check mark") == "check marks" and noun("rolls into", "arrow") == "an arrow"
    assert count(1) > 0 and deal(1, seed=0)["shots"]
    name, six = deal_worlds(1, seed=0)[0]
    assert "note: like" in world_markdown(name, six, [{"film": "last", **six}]) and "note" not in world_markdown(name, six)
    print("PASS ideas.py selfcheck")


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    if "--selfcheck" in sys.argv:
        return selfcheck()
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--shots", type=int, default=6)
    ap.add_argument("--seed", type=int)
    ap.add_argument("--look", help="the user's look, kept as given")
    ap.add_argument("--deals", type=int, default=1)
    ap.add_argument("--count", type=int, metavar="SHOTS")
    ap.add_argument("--worlds", type=int, metavar="N", help="deal N style worlds (up to 8) instead of shots")
    ap.add_argument("--material", help="what the subject is made of or touched by; replaces the world's own material")
    ap.add_argument("-p", "--project", default=".", help="the film's folder: the memory there or above it knows the last films")
    a = ap.parse_args()
    if a.count:
        return print(f"{count(a.count):,} different {a.count}-shot films (lower bound)")
    base = a.seed if a.seed is not None else random.randrange(10**6)
    if a.worlds and a.look:
        return print(f"The user's look wins: {a.look}. Write its six choices ({', '.join(memory.SIX)}) from it.")
    if a.worlds:
        films = memory.styles(Path(a.project))
        return print("\n\n".join(world_markdown(*w, films) for w in deal_worlds(a.worlds, base, a.material)))
    print("\n\n".join(markdown(deal(a.shots, base + k, a.look)) for k in range(a.deals)))


if __name__ == "__main__":
    main()
