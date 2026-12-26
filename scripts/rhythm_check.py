"""rhythm_check.py: measure a video's motion rhythm (how often the frame is still, the longest hold, move lengths,
hard cuts, fps) and judge it against a genre profile.

usage: python rhythm_check.py <video.mp4> [--crop w:h:x:y] [--profile ui-promo] [--json]
       python rhythm_check.py <draft.mp4> --pace     is it fast enough? A note, never a failure
       python rhythm_check.py --selfcheck
How: per-frame mean absolute grey difference on a small downscale (0-255). still = difference < 0.3. A hold or move
run must be longer than 2 frames. A cut is one frame whose difference is > 25 and > 10x the median of its +-6
neighbours; it is COLD when the 4 frames before it are calm (median < 3), MOTION-MASKED when a move ramps into it
(the pro way to hide a cut at peak speed; profiles limit only cold cuts). `--crop` measures only part of the frame (reference reels with side panels).
Profile ui-promo comes from 11 measured 15 s UI promo reels (docs/V11_MASTER_PLAN.md section 3): still 6-32 %,
longest hold ~0.3 s typical, cold cuts 0-1, 60 fps. This is a rhythm gate, never a judgement of design quality.
--pace counts new pictures per 15 s, hits per second and how long a hit takes to settle, and names the seconds where one
picture stays longest. Run it on a cheap draft before the user sees the film: `node film/render.mjs <dir> --scale 0.1 --subs 1`.
Its numbers come from 12 measured UI reels at 60 fps (median 17 pictures, 1.0 hits, settle 167 ms); a 30 fps film settles
10-30 ms slower on paper, and a travelling 3D camera counts as new pictures, so judge 3D by eye.
Needs ffmpeg/ffprobe and numpy.
"""
import argparse
import json
import subprocess
import sys
from statistics import median

PROFILES = {
    "ui-promo": {"max_still_pct": 35, "max_hold_s": 0.7, "max_cold_cuts_per_15s": 1, "min_fps": 50},
}
STILL = 0.3


def parse_rate(raw: str) -> float:
    """ffprobe r_frame_rate ("60/1", sometimes "60/1," or with a newline) -> fps"""
    num, den = (raw.strip().strip(",").split(",")[0].split("/") + ["1"])[:2]
    return float(num) / float(den)


def energy(path: str, crop: str | None = None, size: tuple[int, int] = (96, 170)) -> tuple[list[float], float]:
    import numpy as np
    rate = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=r_frame_rate",
                           "-of", "csv=p=0", path], capture_output=True, text=True, check=True).stdout
    fps = parse_rate(rate)
    w, h = size
    vf = (f"crop={crop}," if crop else "") + f"scale={w}:{h},format=gray"
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-vf", vf, "-f", "rawvideo", "-"],
                         capture_output=True, check=True).stdout
    frames = np.frombuffer(raw, np.uint8).reshape(-1, h, w).astype(np.float32)
    return np.abs(np.diff(frames, axis=0)).mean(axis=(1, 2)).tolist(), fps


def _runs(mask: list[bool]) -> list[int]:
    out, n = [], 0
    for v in mask:
        if v:
            n += 1
        elif n:
            out.append(n)
            n = 0
    if n:
        out.append(n)
    return [r for r in out if r > 2]


def measure(d: list[float], fps: float, still: float = STILL) -> dict:
    is_still = [v < still for v in d]
    holds, moves = _runs(is_still), _runs([not s for s in is_still])
    cuts = cold = 0
    for i, v in enumerate(d):
        nb = d[max(0, i - 6):i] + d[i + 1:i + 7]
        if v > 25 and v > 10 * max(median(nb) if nb else 0, 0.01):
            cuts += 1
            before = d[max(0, i - 4):i]
            cold += (median(before) if before else 0) < 3  # calm before = cold cut; a ramp before = motion-masked
    return {
        "still_pct": round(100 * sum(is_still) / max(1, len(d)), 1),
        "longest_hold_s": round(max(holds, default=0) / fps, 3),
        "median_move_s": round(median(moves) / fps, 3) if moves else 0.0,
        "moves": len(moves),
        "cuts": cuts,
        "cold_cuts": cold,
        "duration_s": round((len(d) + 1) / fps, 2),
        "fps": round(fps, 2),
    }


def verdict(m: dict, profile: str) -> list[str]:
    p, bad = PROFILES[profile], []
    if m["still_pct"] > p["max_still_pct"]:
        bad.append(f"still {m['still_pct']}% > {p['max_still_pct']}%")
    if m["longest_hold_s"] > p["max_hold_s"]:
        bad.append(f"longest hold {m['longest_hold_s']}s > {p['max_hold_s']}s")
    allowed = p["max_cold_cuts_per_15s"] * max(1.0, m["duration_s"] / 15)
    if m["cold_cuts"] > allowed:
        bad.append(f"cold cuts {m['cold_cuts']} > {allowed:g}")
    if m["fps"] < p["min_fps"]:
        bad.append(f"fps {m['fps']} < {p['min_fps']}")
    return bad


def pace(path: str, crop: str | None = None) -> dict:
    """new pictures, hits and the slowest stretches of a film, whatever its size"""
    import numpy as np
    vf = (f"crop={crop}," if crop else "") + "fps=60,scale=108:192,format=gray"
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-vf", vf, "-f", "rawvideo", "-"], capture_output=True, check=True).stdout
    return pace_of(np.frombuffer(raw, np.uint8).reshape(-1, 192, 108).astype(np.float32))


def pace_of(f) -> dict:
    import numpy as np
    d = np.convolve(np.abs(np.diff(f, axis=0)).mean((1, 2)), [.25, .5, .25], "same")
    n, sec = len(d), len(d) / 60
    hits = [i for i in range(3, n - 3) if d[i] == d[max(0, i - 9):i + 10].max() and d[i] > 1.6 and d[i] > 1.8 * np.median(d[max(0, i - 30):i + 31])]

    def settle(i: int) -> float:
        j = i
        while j < n - 1 and d[j] > .25 * d[i]:
            j += 1
        return (j - i) / 60 * 1000
    small = f.reshape(len(f), 16, 12, 9, 12).mean((2, 4))
    at = [0]
    for i in range(1, len(small)):  # a new picture: far from the last one, and at least 0.4 s after it
        if i - at[-1] >= 24 and np.abs(small[i] - small[at[-1]]).mean() > 18:
            at.append(i)
    gaps = sorted(((b - a) / 60, a / 60) for a, b in zip(at, at[1:] + [n]))[::-1]
    return {"pictures_per_15s": round(len(at) / sec * 15, 1), "hits_per_s": round(len(hits) / sec, 2),
            "settle_ms": round(float(np.median([settle(i) for i in hits]))) if hits else 0,
            "slowest": [f"{t:.1f}-{t + g:.1f} s" for g, t in gaps[:3] if g > 1.5]}


def pace_note(p: dict) -> str:
    slow = p["pictures_per_15s"] < 14 and p["hits_per_s"] < .9
    return (f"{p['pictures_per_15s']} new pictures per 15 s (lively: 14-20), {p['hits_per_s']} hits a second (lively: 0.9+), a hit settles in {p['settle_ms']} ms\n"
            + ("one picture stays longest at " + ", ".join(p["slowest"]) + "\n" if p["slowest"] else "")
            + ("note: SLOW. Add new pictures in those seconds; faster curves alone do not help. Fine if the spec's Pace line says calm" if slow else "note: the pace is lively"))


def selfcheck() -> None:
    import numpy as np
    slow = np.zeros((900, 192, 108), np.float32)
    fast = np.repeat(np.where(np.arange(20) % 2, 200, 20).astype(np.float32), 45)[:, None, None] * np.ones((1, 192, 108), np.float32)
    assert "SLOW" in pace_note(pace_of(slow)) and pace_of(slow)["slowest"] == ["0.0-15.0 s"]
    assert pace_of(fast)["pictures_per_15s"] >= 19 and "lively" in pace_note(pace_of(fast)).splitlines()[-1]
    assert measure([0.0] * 100, 60.0)["still_pct"] == 100
    moving = measure([3.0] * 100, 60.0)
    assert moving["moves"] == 1 and moving["longest_hold_s"] == 0 and moving["cuts"] == 0
    assert measure([2.0] * 20 + [90.0] + [2.0] * 20, 60.0)["cuts"] == 1
    assert measure([2.0] * 10 + [4.0, 8.0, 12.0, 16.0, 90.0] + [2.0] * 10, 60.0)["cold_cuts"] == 0
    assert verdict({"still_pct": 10, "longest_hold_s": 0.3, "cold_cuts": 0, "duration_s": 15, "fps": 60}, "ui-promo") == []
    print("selfcheck ok")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("video", nargs="?")
    ap.add_argument("--crop")
    ap.add_argument("--profile", choices=sorted(PROFILES), default="ui-promo")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--pace", action="store_true")
    ap.add_argument("--selfcheck", action="store_true")
    a = ap.parse_args()
    if a.selfcheck:
        selfcheck()
        return 0
    if not a.video:
        ap.error("video required")
    if a.pace:
        p = pace(a.video, a.crop)
        print(json.dumps(p) if a.json else pace_note(p))
        return 0
    d, fps = energy(a.video, a.crop)
    m = measure(d, fps)
    bad = verdict(m, a.profile)
    if a.json:
        print(json.dumps({**m, "profile": a.profile, "pass": not bad, "failures": bad}))
    else:
        print(" ".join(f"{k}={v}" for k, v in m.items()))
        print(f"{'PASS' if not bad else 'FAIL'} [{a.profile}]" + ("" if not bad else ": " + "; ".join(bad)))
    return 0 if not bad else 1


if __name__ == "__main__":
    sys.exit(main())
