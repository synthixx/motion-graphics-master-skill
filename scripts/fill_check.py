"""fill_check.py: measure how much of the frame the focal content fills, and catch the "small card on a void" look.

usage: python fill_check.py <video.mp4> [--crop w:h:x:y] [--fps 4] [--profile ui-promo] [--json]
       python fill_check.py --selfcheck
How: frames sampled at --fps, grey, downscaled to 180 px wide. A pixel is content when |dx|+|dy| > 12 (0-255), so a
soft gradient ground, blur and grain are not content. Fill = the larger of width and height of the 2-98 % trimmed box
around the content pixels, as a fraction of the frame. It is 0 when under 0.2 % of the pixels are content (an empty
frame). Profile ui-promo comes from the same 12 measured UI reels as rhythm_check, each measured inside its video panel:
median fill 0.77-0.96, and at most 9 % of samples below 0.5. It measures size only, never whether the frame is good.
Needs ffmpeg/ffprobe and numpy.
"""
import argparse
import json
import subprocess
import sys
from statistics import median

PROFILES = {
    "ui-promo": {"min_median_fill": 0.6, "small_below": 0.5, "max_small_pct": 20},
}
THRESH = 12.0
WIDTH = 180


def focal_fill(frame, thresh: float = THRESH) -> float:
    """frame: 2-D grey array (0-255). 0 = empty, 1 = content edge to edge on at least one axis"""
    import numpy as np
    f = np.asarray(frame, dtype=np.float32)
    g = np.abs(np.diff(f, axis=1))[:-1, :] + np.abs(np.diff(f, axis=0))[:, :-1]
    ys, xs = np.nonzero(g > thresh)
    if len(xs) < 0.002 * g.size:
        return 0.0
    x0, x1 = np.percentile(xs, [2, 98])
    y0, y1 = np.percentile(ys, [2, 98])
    return float(max((x1 - x0) / g.shape[1], (y1 - y0) / g.shape[0]))


def summarize(fills: list[float], small_below: float = 0.5) -> dict:
    s = sorted(fills)
    return {
        "median_fill": round(median(s), 3) if s else 0.0,
        "p10_fill": round(s[int(0.1 * (len(s) - 1))], 3) if s else 0.0,
        "small_pct": round(100 * sum(v < small_below for v in s) / max(1, len(s)), 1),
        "samples": len(s),
    }


def verdict(m: dict, profile: str) -> list[str]:
    p, bad = PROFILES[profile], []
    if m["median_fill"] < p["min_median_fill"]:
        bad.append(f"median fill {m['median_fill']} < {p['min_median_fill']}")
    if m["small_pct"] > p["max_small_pct"]:
        bad.append(f"{m['small_pct']}% of frames fill < {p['small_below']} (> {p['max_small_pct']}%): small object on an empty frame")
    return bad


def frames(path: str, crop: str | None = None, fps: float = 4.0):
    import numpy as np
    if crop:
        W, H = (int(v) for v in crop.split(":")[:2])
    else:
        out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height",
                              "-of", "csv=p=0", path], capture_output=True, text=True, check=True).stdout
        W, H = (int(v) for v in out.strip().strip(",").split(",")[:2])
    h = max(2, round(WIDTH * H / W / 2) * 2)
    vf = (f"crop={crop}," if crop else "") + f"fps={fps},scale={WIDTH}:{h},format=gray"
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-vf", vf, "-f", "rawvideo", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, h, WIDTH)


def selfcheck() -> None:
    import numpy as np
    ground = np.tile(np.linspace(40, 90, 320, dtype=np.float32)[:, None], (1, 180))
    assert focal_fill(ground) == 0.0
    big = ground.copy(); big[40:280, 10:170] = 235
    assert focal_fill(big) > 0.8
    assert summarize([0.9, 0.2])["small_pct"] == 50.0
    assert verdict({"median_fill": 0.85, "small_pct": 5.0}, "ui-promo") == []
    print("selfcheck ok")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("video", nargs="?")
    ap.add_argument("--crop")
    ap.add_argument("--fps", type=float, default=4.0)
    ap.add_argument("--profile", choices=sorted(PROFILES), default="ui-promo")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--selfcheck", action="store_true")
    a = ap.parse_args()
    if a.selfcheck:
        selfcheck()
        return 0
    if not a.video:
        ap.error("video required")
    fills = [focal_fill(f) for f in frames(a.video, a.crop, a.fps)]
    m = summarize(fills, PROFILES[a.profile]["small_below"])
    bad = verdict(m, a.profile)
    if a.json:
        print(json.dumps({**m, "profile": a.profile, "pass": not bad, "failures": bad,
                          "fills": [round(v, 2) for v in fills]}))
    else:
        print(" ".join(f"{k}={v}" for k, v in m.items()))
        low = [f"{i / a.fps:.2f}s" for i, v in enumerate(fills) if v < PROFILES[a.profile]["small_below"]]
        if low:
            print("small at: " + ", ".join(low[:20]))
        print(f"{'PASS' if not bad else 'FAIL'} [{a.profile}]" + ("" if not bad else ": " + "; ".join(bad)))
    return 0 if not bad else 1


if __name__ == "__main__":
    sys.exit(main())
