"""variety_check.py: does a film sit in one layout all the way? Prints a NOTE, never a failure.

usage: python variety_check.py <film.mp4> [--json]
       python variety_check.py --selfcheck
How: 4 frames a second, small. Where the edges sit (a 12 x 3 map, its mean taken away so that paper fibre or cloth over
the whole frame counts for nothing) is the layout. Frames that keep one layout are one picture; the family is the largest
group of pictures that look like one of them; share = how much of the film that family fills.
Tried on finished films, 2026-12-28: two that repeat "headline over a card" 98 and 88 %, a plain film with small things in the middle
64 %, a mixed one 42 %, our own slow intro 36 %, four very different shots 24 %. So it finds the clear cases and lets the milder ones
pass (the intro does repeat itself): whether two shots feel alike is for your eyes on the sheet.
Needs ffmpeg/ffprobe and numpy.
"""
import argparse
import json
import subprocess
import sys

ALIKE, LONG = 60, 6          # % of the film, seconds one picture may stay before it counts as the whole story


def layout(frame):
    """160x90 or 90x160 RGB -> where its edges sit, as one vector of length 1 (or 0 for an empty frame)"""
    import numpy as np
    g = frame.astype(np.float32).mean(2)
    e = np.minimum(np.abs(np.diff(g, axis=1))[:-1] + np.abs(np.diff(g, axis=0))[:, :-1], 40)
    (h, w), (r, c) = e.shape, ((12, 3) if e.shape[0] > e.shape[1] else (3, 12))
    s = np.sqrt(e[:h // r * r, :w // c * c].reshape(r, h // r, c, w // c).mean((1, 3)).ravel())
    s -= s.mean()
    n = np.linalg.norm(s)
    return s / n if n > .3 else s * 0


def measure(path, fps=4, same=.8, family=.5) -> dict:
    import numpy as np
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "csv=p=0", str(path)], capture_output=True, text=True)
    if r.returncode or not r.stdout.strip():
        raise ValueError(f"{path}: not a film ffprobe can read")
    w, h = map(int, r.stdout.strip().strip(",").split(",")[:2])
    w, h = (160, 90) if w >= h else (90, 160)
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-an", "-vf", f"fps={fps},scale={w}:{h}:flags=area", "-pix_fmt", "rgb24", "-f", "rawvideo", "-"], capture_output=True, check=True).stdout
    v = np.array([layout(f) for f in np.frombuffer(raw, np.uint8).reshape(-1, h, w, 3)])
    if len(v) < 2:
        raise ValueError(f"{path}: too short to compare pictures (under 0.5 s)")
    like = lambda a, b: 1. if not a.any() and not b.any() else float(a @ b)  # noqa: E731
    runs, i = [], 0
    while i < len(v):
        j = i + 1
        while j < len(v) and like(v[i], v[j]) >= same:
            j += 1
        if j - i >= 2:
            runs.append((i, j))
        i = j
    kin = max(([b for b in runs if like(v[a[0]], v[b[0]]) >= family] for a in runs), key=lambda k: sum(j - i for i, j in k), default=[])
    return {"pictures": len(runs), "share": round(100 * sum(j - i for i, j in kin) / len(v)), "times": [(i / fps, j / fps) for i, j in kin]}


def note(m: dict) -> str:
    s = f"{m['pictures']} pictures; the largest group with one layout fills {m['share']} % of the film"
    if m["share"] >= ALIKE and (len(m["times"]) > 1 or any(b - a > LONG for a, b in m["times"])):
        s += ("\nNOTE: one layout most of the way, at " + ", ".join(f"{a:.1f}-{b:.1f} s" for a, b in m["times"])
              + "\nGive some of these shots another kind of frame (Frame: in the spec): very close, from above, split, many of one thing, words only")
    return s


def selfcheck() -> None:
    import numpy as np
    a, b = np.full((160, 90, 3), 220, np.uint8), np.full((160, 90, 3), 220, np.uint8)
    a[10:30, 10:80:2], b[110:150, 10:80:2] = 20, 20
    assert layout(a) @ layout(a) > .99 and layout(a) @ layout(b) < .5
    assert "NOTE" in note({"pictures": 4, "share": 90, "times": [(0, 2), (2, 4)]}) and "NOTE" not in note({"pictures": 1, "share": 100, "times": [(0, 5)]})
    print("selfcheck ok")


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("film", nargs="?")
    p.add_argument("--json", action="store_true")
    p.add_argument("--selfcheck", action="store_true")
    a = p.parse_args()
    if a.selfcheck:
        return selfcheck()
    if not a.film:
        p.error("a film is needed: python variety_check.py <film.mp4>")
    try:
        m = measure(a.film)
    except ValueError as e:
        print(e, file=sys.stderr)
        sys.exit(2)
    print(json.dumps(m) if a.json else note(m))


if __name__ == "__main__":
    main()
