"""format_check.py: is the second format a re-composition, or just a centre crop of the first?

usage: python format_check.py narrow.mp4 wide.mp4      (e.g. out/main-9x16.mp4 out/main-16x9.mp4, same film)
       python format_check.py --selfcheck
Samples 1 frame per second from both renders, centre-crops the wide frame to the narrow aspect and correlates the two.
A median correlation above 0.9 means the narrow film IS the middle of the wide one: the layout was not re-composed
(captions or the hero cut off at the sides, type sized for the other screen). Re-compose with useLayout() instead.
Needs numpy + ffmpeg. Pair it with fill_check.py on each format.
"""
import subprocess, sys
import numpy as np

LIMIT = 0.9


def _resample(a, h, w):
    ys = (np.arange(h) * a.shape[0] / h).astype(int)
    xs = (np.arange(w) * a.shape[1] / w).astype(int)
    return a[ys][:, xs]


def crop_score(narrow, wide) -> float:
    """correlation of the narrow frame with the centre crop (same aspect) of the wide frame; 0 for flat frames"""
    nh, nw = narrow.shape
    wh, ww = wide.shape
    a = nw / nh
    if ww / wh > a:
        cw = int(round(wh * a)); x = (ww - cw) // 2
        crop = wide[:, x:x + cw]
    else:
        ch = int(round(ww / a)); y = (wh - ch) // 2
        crop = wide[y:y + ch]
    h, w = 64, max(1, int(round(64 * a)))
    p, q = _resample(narrow, h, w).ravel().astype(float), _resample(crop, h, w).ravel().astype(float)
    if p.std() < 1e-6 or q.std() < 1e-6:
        return 0.0
    return float(np.corrcoef(p, q)[0, 1])


def verdict(scores) -> str:
    return "FAIL" if scores and float(np.median(scores)) > LIMIT else "PASS"


def size(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height",
                          "-of", "csv=p=0", path], capture_output=True, text=True, check=True).stdout.strip().split(",")
    return int(out[0]), int(out[1])


def decode_sizes(narrow_wh, wide_wh):
    """narrow at 180 px wide; wide at the narrow's height, so its centre crop has the same pixel scale (no aliasing)"""
    even = lambda v: int(round(v / 2)) * 2
    nh = even(180 * narrow_wh[1] / narrow_wh[0])
    return (180, nh), (even(nh * wide_wh[0] / wide_wh[1]), nh)


def frames(path, wh):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-vf", f"fps=1,scale={wh[0]}:{wh[1]}", "-f", "rawvideo",
                          "-pix_fmt", "gray", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, wh[1], wh[0])


def selfcheck():
    w = np.random.default_rng(1).random((90, 160)).repeat(2, 0).repeat(2, 1)
    assert crop_score(w[:, 109:211], w) > 0.95
    assert crop_score(np.random.default_rng(2).random((160, 90)), w) < 0.5
    assert decode_sizes((1080, 1920), (1920, 1080)) == ((180, 320), (568, 320))
    assert verdict([0.99, 0.98]) == "FAIL" and verdict([0.1]) == "PASS" and verdict([]) == "PASS"
    print("selfcheck ok")


if __name__ == "__main__":
    if "--selfcheck" in sys.argv:
        selfcheck(); sys.exit()
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    n, w = sys.argv[1], sys.argv[2]
    if size(n)[0] / size(n)[1] > size(w)[0] / size(w)[1]:  # n = the narrower (taller) film
        n, w = w, n
    ns, ws = decode_sizes(size(n), size(w))
    a, b = frames(n, ns), frames(w, ws)
    s = [crop_score(x.astype(float), y.astype(float)) for x, y in zip(a, b)]
    v = verdict(s)
    print(f"{v}: centre-crop similarity median {np.median(s):.2f} over {len(s)} s (FAIL above {LIMIT}: a crop, not a re-composition)")
    sys.exit(v == "FAIL")
