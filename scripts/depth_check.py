"""depth_check.py: catch the flat-promo look, where the camera never travels and the layers never part.

usage: python depth_check.py <video.mp4> [--crop w:h:x:y] [--fps 4] [--profile ui-promo] [--json]
       python depth_check.py --selfcheck
How: frames sampled at --fps, grey, 160 px wide, cut into a 4x4 grid. Each block's shift between two samples comes
from phase correlation (sub-pixel). A block with no texture cannot be seen to move, so it counts as still. A pair of
samples is *camera* when at least half the blocks move >= 0.5 px (the whole world moves), and *parallax* when two or
more blocks move and the fastest moves over twice the slowest (layers at different depths). Profile ui-promo, measured
2026-12-18: 12 reference UI reels inside their video panel had camera 42-78 % and parallax 69-94 %; two promos the
owner judged flat had camera 17-19 % and parallax 36-46 %. V13 direction: a camera pair is a *glide* when the moving blocks
all slide the same way (mean vector >= 0.8 of the mean length); its direction goes in one of 8 45-degree bins. pan % = glides
among camera pairs, one way % = the most common bin among camera pairs, longest glide = the longest run of same-bin glides.
The same 12 reels (2026-12-18): pan 0-30 %, one way 0-13 %, longest glide <= 0.5 s; the JARVIS skydive film the owner called
"only scroll animation" had 39 %, 29 % and 1.5 s. Zooms, morphs and orbits are not glides. It measures movement only, never
whether the film is good.
Needs ffmpeg/ffprobe and numpy.
"""
import argparse
import json
import subprocess
import sys

PROFILES = {
    "ui-promo": {"min_camera_pct": 35.0, "min_parallax_pct": 60.0, "max_pan_pct": 35.0, "max_one_way_pct": 20.0,
                 "max_glide_s": 0.75},
}
WIDTH = 160
GRID = 4
MOVE_PX = 0.5
MIN_STD = 4.0  # a block flatter than this has no texture to show movement
MIN_PEAK = 0.1  # weaker phase-correlation peaks are noise, not a match


def _vec(a, b) -> tuple[float, float, float]:
    """(dx, dy, peak strength) of b against a"""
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
    return float(dx), float(dy), float(r.max())


def block_vectors(a, b, grid: int = GRID) -> list:
    """per-block (dx, dy) between two grey frames; None where a block has no texture or no clear match"""
    import numpy as np
    a, b = np.asarray(a, np.float32), np.asarray(b, np.float32)
    bh, bw = a.shape[0] // grid, a.shape[1] // grid
    out = []
    for y in range(grid):
        for x in range(grid):
            A = a[y * bh:(y + 1) * bh, x * bw:(x + 1) * bw]
            B = b[y * bh:(y + 1) * bh, x * bw:(x + 1) * bw]
            if A.std() < MIN_STD or B.std() < MIN_STD:
                out.append(None)
                continue
            dx, dy, peak = _vec(A, B)
            out.append((dx, dy) if peak > MIN_PEAK else None)
    return out


def block_shifts(a, b, grid: int = GRID) -> list[float]:
    """per-block movement in px between two grey frames; 0 where a block has no texture or no clear match"""
    import math
    return [math.hypot(*v) if v else 0.0 for v in block_vectors(a, b, grid)]


def glide_bin(vectors: list) -> int | None:
    """direction bin 0-7 (45 degrees each, 0 = +x) when the whole world slides one way, else None (still, zoom, morph)"""
    import math
    moving = [v for v in vectors if v and math.hypot(*v) >= MOVE_PX]
    if not vectors or len(moving) < 0.5 * len(vectors):
        return None
    vx, vy = sum(v[0] for v in moving) / len(moving), sum(v[1] for v in moving) / len(moving)
    if math.hypot(vx, vy) < 0.8 * sum(math.hypot(*v) for v in moving) / len(moving):
        return None
    return int(((math.degrees(math.atan2(vy, vx)) + 22.5) % 360) // 45)


def pair_flags(shifts: list[float]) -> tuple[bool, bool]:
    """(camera, parallax) for one pair of samples"""
    moving = [s for s in shifts if s >= MOVE_PX]
    camera = len(moving) >= 0.5 * len(shifts) if shifts else False
    parallax = len(moving) >= 2 and max(moving) > 2 * min(moving)
    return camera, parallax


MIN_DIR_MOVES = 20  # pan / one-way % are judged from 20 moving pairs (5 s at 4 fps); the reels they were set on are 15 s+


def summarize(pairs: list[tuple[bool, bool]], bins: list | None = None, fps: float = 4.0) -> dict:
    n = len(pairs)
    m = {
        "camera_pct": round(100 * sum(c for c, _ in pairs) / n, 1) if n else 0.0,
        "parallax_pct": round(100 * sum(p for _, p in pairs) / n, 1) if n else 0.0,
        "pairs": n,
    }
    if bins is not None:
        cams = max(1, sum(c for c, _ in pairs))
        glides = [b for (c, _), b in zip(pairs, bins) if c and b is not None]
        run = best = 0
        for i, b in enumerate(bins):
            run = run + 1 if b is not None and i and bins[i - 1] == b else (1 if b is not None else 0)
            best = max(best, run)
        m.update(camera_moves=cams, pan_pct=round(100 * len(glides) / cams, 1),
                 one_way_pct=round(100 * max((glides.count(k) for k in set(glides)), default=0) / cams, 1),
                 longest_glide_s=round(best / fps, 2))
    return m


def verdict(m: dict, profile: str) -> list[str]:
    p = PROFILES[profile]
    if m["pairs"] < 1:
        return ["video too short: fewer than 2 samples"]
    bad = []
    if m["camera_pct"] < p["min_camera_pct"]:
        bad.append(f"camera travels in {m['camera_pct']}% of samples < {p['min_camera_pct']}%: the world never moves")
    if m["parallax_pct"] < p["min_parallax_pct"]:
        bad.append(f"parallax in {m['parallax_pct']}% of samples < {p['min_parallax_pct']}%: everything sits on one plane")
    judged = m.get("camera_moves", MIN_DIR_MOVES) >= MIN_DIR_MOVES  # a 4 s clip: one sample swings the ratios by 7 %
    if judged and m.get("pan_pct", 0) > p["max_pan_pct"]:
        bad.append(f"the camera slides flat in {m['pan_pct']}% of its moves > {p['max_pan_pct']}%: zoom, orbit, dive or morph instead")
    if judged and m.get("one_way_pct", 0) > p["max_one_way_pct"]:
        bad.append(f"{m['one_way_pct']}% of camera moves go one way > {p['max_one_way_pct']}%: it reads as a scroll; change direction")
    if m.get("longest_glide_s", 0) > p["max_glide_s"]:
        bad.append(f"a {m['longest_glide_s']} s glide with nothing else changing > {p['max_glide_s']} s: dead speed; land on an event")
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
    vecs = [block_vectors(x, y) for x, y in zip(F[:-1], F[1:])]
    import math
    pairs = [pair_flags([math.hypot(*v) if v else 0.0 for v in vs]) for vs in vecs]
    m = summarize(pairs, [glide_bin(vs) for vs in vecs], a.fps)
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
