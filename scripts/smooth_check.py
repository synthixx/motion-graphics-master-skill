"""smooth_check.py: find the frames where motion jumps (looks like "the card got stuck / glitched") or freezes.

usage: python smooth_check.py <video.mp4> [--from F --to F] [--k 6]     (render a QA copy first, e.g.
       npx remotion render src/index.ts Main out/qa.mp4 --scale 0.4 --frames 0-400  -- never the owner's final)
       python smooth_check.py --selfcheck
How: ffmpeg signalstats YDIF = mean luma change between consecutive frames. Inside a move YDIF changes gradually.
  SPIKE  a frame whose change is > k x the local median AND > 4 (a jump: an ease-out from rest, a blur toggling at
         a threshold, an element popping in at full size)
  FREEZE a frame with ~0 change between two moving frames (a stop-start hold inside a move)
Cuts are spikes too: the report lists them so you can check each one is a planned cut (≤ 2 cold cuts per video).
Fix: start resting objects with M.softInOut (stage3d track() does this), fade blur in with a ramp, never toggle it.
"""
import re, subprocess, sys
from statistics import median


def ydif(path: str, scale: float = 0.4) -> list[float]:
    cmd = ["ffmpeg", "-v", "error", "-i", path, "-vf", f"scale=iw*{scale}:-2,signalstats,metadata=print:key=lavfi.signalstats.YDIF:file=-", "-f", "null", "-"]
    out = subprocess.run(cmd, capture_output=True, text=True).stdout
    return [float(v) for v in re.findall(r"YDIF=([\d.]+)", out)]


def analyse(d: list[float], k: float = 6.0, lo: int = 0, hi: int | None = None):
    hi = len(d) if hi is None else min(hi, len(d))
    spikes, freezes = [], []
    for i in range(max(lo, 1), hi):
        win = d[max(0, i - 6):i] + d[i + 1:i + 7]
        med = median(win) if win else 0
        if d[i] > 4 and d[i] > k * max(med, 0.3):
            spikes.append((i, d[i], med))
        prev, nxt = d[i - 1], d[i + 1] if i + 1 < len(d) else 0
        if d[i] < 0.05 and prev > 0.8 and nxt > 0.8:
            freezes.append((i, prev, nxt))
    return spikes, freezes


def group(spikes):
    """consecutive spike frames = one event (a 3-frame wipe is one planned transition, not three glitches)"""
    ev = []
    for s in spikes:
        if ev and s[0] - ev[-1][-1][0] <= 2:
            ev[-1].append(s)
        else:
            ev.append([s])
    return ev


def report(d, spikes, freezes) -> bool:
    moving = [x for x in d if x > 0.05]
    print(f"{len(d)} frames · median change {median(moving) if moving else 0:.2f} · {len(spikes)} spike(s) · {len(freezes)} freeze(s)")
    events = group(spikes)
    for ev in events:
        a, b, v = ev[0][0], ev[-1][0], max(x[1] for x in ev)
        kind = "wipe/flip over %d f" % (b - a + 1) if b > a else "1-frame jump"
        print(f"SPIKE  f{a}{'-' + str(b) if b > a else '':<6} peak {v:6.2f}  {kind}  (planned cut/flip? else ease, colour or blur switching in one frame)")
    for i, a, b in freezes:
        print(f"FREEZE f{i:<5} still frame between moving frames ({a:.2f} -> 0 -> {b:.2f})")
    ok = len(events) <= 2 and not freezes
    print("PASS" if ok else "FAIL: fix the frames above (<= 2 events allowed = the planned cuts / ground flips)")
    return ok


def selfcheck():
    smooth = [0.0] + [1.0 + 0.1 * (i % 5) for i in range(60)]
    s, f = analyse(smooth)
    assert not s and not f, (s, f)
    bad = smooth[:]; bad[20] = 14.0; bad[40] = 0.0
    s, f = analyse(bad)
    assert [x[0] for x in s] == [20] and [x[0] for x in f] == [40], (s, f)
    assert len(group([(5, 9, 1), (6, 9, 1), (7, 9, 1), (30, 9, 1)])) == 2
    print("selfcheck ok")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    a = sys.argv[1:]
    if "--selfcheck" in a:
        selfcheck(); sys.exit()
    if not a:
        print(__doc__); sys.exit(2)
    opt = lambda n, dflt: type(dflt)(a[a.index(n) + 1]) if n in a else dflt
    d = ydif(a[0])
    if not d:
        print("no frames read (is ffmpeg on PATH?)"); sys.exit(2)
    sp, fr = analyse(d, opt("--k", 6.0), opt("--from", 0), opt("--to", len(d)))
    sys.exit(0 if report(d, sp, fr) else 1)
