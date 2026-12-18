"""depth_check.py: catch the flat-promo look, where the camera never travels and the layers never part.

usage: python depth_check.py <video.mp4> [--crop w:h:x:y] [--fps 4] [--profile ui-promo] [--json]
       python depth_check.py --selfcheck
How: frames sampled at --fps, grey, 160 px wide, cut into a 4x4 grid. Each block's shift between two samples comes
from phase correlation (sub-pixel). A block with no texture cannot be seen to move, so it counts as still. A pair of
samples is *camera* when at least half the blocks move >= 0.5 px (the whole world moves), and *parallax* when two or
more blocks move and the fastest moves over twice the slowest (layers at different depths). Profile ui-promo, measured
2026-12-18: 12 reference UI reels inside their video panel had camera 42-78 % and parallax 69-94 %; two promos the
owner judged flat had camera 17-19 % and parallax 36-46 %. It measures movement only, never whether the film is good.
Needs ffmpeg/ffprobe and numpy.
"""
import argparse
import json
import subprocess
import sys

PROFILES = {
    "ui-promo": {"min_camera_pct": 35.0, "min_parallax_pct": 60.0},
}
WIDTH = 160
GRID = 4
MOVE_PX = 0.5
MIN_STD = 4.0  # a block flatter than this has no texture to show movement
MIN_PEAK = 0.1  # weaker phase-correlation peaks are noise, not a match


def _shift(a, b) -> tuple[float, float]:
    """(pixels moved, peak strength) of b against a"""
    import numpy as np
    win = np.outer(np.hanning(a.shape[0]), np.hanning(a.shape[1]))
    R = np.fft.fft2((a - a.mean()) * win) * np.conj(np.fft.fft2((b - b.mean()) * win))
    r = np.fft.ifft2(R / (np.abs(R) + 1e-9)).real
    h, w = r.shape
    i, j = np.unravel_index(r.argmax(), r.shape)

    def sub(c, n, m1, p1):
        d = m1 - 2 * r[i, j] + p1
        c = c + (0.5 * (m1 - p1) / d if d else 0.0)
        return c - n if c > n / 2 else c

    dy = sub(i, h, r[(i - 1) % h, j], r[(i + 1) % h, j])
    dx = sub(j, w, r[i, (j - 1) % w], r[i, (j + 1) % w])
    return float(np.hypot(dy, dx)), float(r.max())


def block_shifts(a, b, grid: int = GRID) -> list[float]:
    """per-block movement in px between two grey frames; 0 where a block has no texture or no clear match"""
    import numpy as np
    a, b = np.asarray(a, np.float32), np.asarray(b, np.float32)
    bh, bw = a.shape[0] // grid, a.shape[1] // grid
    out = []
    for y in range(grid):
        for x in range(grid):
            A = a[y * bh:(y + 1) * bh, x * bw:(x + 1) * bw]
            B = b[y * bh:(y + 1) * bh, x * bw:(x + 1) * bw]
            if A.std() < MIN_STD or B.std() < MIN_STD:
                out.append(0.0)
                continue
            s, peak = _shift(A, B)
            out.append(s if peak > MIN_PEAK else 0.0)
    return out


def pair_flags(shifts: list[float]) -> tuple[bool, bool]:
    """(camera, parallax) for one pair of samples"""
    moving = [s for s in shifts if s >= MOVE_PX]
    camera = len(moving) >= 0.5 * len(shifts) if shifts else False
    parallax = len(moving) >= 2 and max(moving) > 2 * min(moving)
    return camera, parallax


def summarize(pairs: list[tuple[bool, bool]]) -> dict:
    n = len(pairs)
    return {
        "camera_pct": round(100 * sum(c for c, _ in pairs) / n, 1) if n else 0.0,
        "parallax_pct": round(100 * sum(p for _, p in pairs) / n, 1) if n else 0.0,
        "pairs": n,
    }


def verdict(m: dict, profile: str) -> list[str]:
    p = PROFILES[profile]
    if m["pairs"] < 1:
        return ["video too short: fewer than 2 samples"]
    bad = []
    if m["camera_pct"] < p["min_camera_pct"]:
        bad.append(f"camera travels in {m['camera_pct']}% of samples < {p['min_camera_pct']}%: the world never moves")
    if m["parallax_pct"] < p["min_parallax_pct"]:
        bad.append(f"parallax in {m['parallax_pct']}% of samples < {p['min_parallax_pct']}%: everything sits on one plane")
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
    rng = np.random.default_rng(0)
    world = rng.uniform(0, 255, (90, 200)).astype(np.float32)
    world = (world + np.roll(world, 1, 0) + np.roll(world, 1, 1)) / 3
    assert pair_flags(block_shifts(world[:, :160], world[:, :160])) == (False, False)
    assert pair_flags(block_shifts(world[:, :160], world[:, 3:163]))[0]
    assert verdict(summarize([(True, True)] * 3), "ui-promo") == []
    assert len(verdict(summarize([(False, False)] * 3), "ui-promo")) == 2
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
    F = frames(a.video, a.crop, a.fps)
    pairs = [pair_flags(block_shifts(x, y)) for x, y in zip(F[:-1], F[1:])]
    m = summarize(pairs)
    bad = verdict(m, a.profile)
    if a.json:
        print(json.dumps({**m, "profile": a.profile, "pass": not bad, "failures": bad}))
    else:
        print(" ".join(f"{k}={v}" for k, v in m.items()))
        still = [f"{i / a.fps:.2f}s" for i, (c, _) in enumerate(pairs) if not c]
        if still:
            print("camera still at: " + ", ".join(still[:20]) + (" …" if len(still) > 20 else ""))
        print(f"{'PASS' if not bad else 'FAIL'} [{a.profile}]" + ("" if not bad else ": " + "; ".join(bad)))
    return 0 if not bad else 1


if __name__ == "__main__":
    sys.exit(main())
