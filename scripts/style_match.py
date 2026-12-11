"""style_match.py: does the built film still look like its style frame (the "Look Lock" image)?
usage: python style_match.py style.png still1.png still2.png ... [--board out.jpg] [--de 28] [--lum 0.25]
       python style_match.py --selfcheck
Per still it prints: palette distance (mean CIE76 dE of the style frame's 5 main colours to the nearest main colour of
the still; lower = closer), brightness gap (0-1) and OK/DRIFT. Exit 1 if the median still drifts. The board puts the
style frame first, then every still, so you also LOOK at it (numbers catch palette drift, not bad art).
needs numpy + Pillow.
"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image


def load(p, w=160):
    im = Image.open(p).convert("RGB")
    return im.resize((w, max(1, round(im.height * w / im.width))))


def to_lab(rgb):
    c = rgb / 255.0
    c = np.where(c > 0.04045, ((c + 0.055) / 1.055) ** 2.4, c / 12.92)
    m = np.array([[0.4124, 0.3576, 0.1805], [0.2126, 0.7152, 0.0722], [0.0193, 0.1192, 0.9505]])
    xyz = (c @ m.T) / np.array([0.95047, 1.0, 1.08883])
    f = np.where(xyz > 0.008856, np.cbrt(xyz), 7.787 * xyz + 16 / 116)
    return np.stack([116 * f[..., 1] - 16, 500 * (f[..., 0] - f[..., 1]), 200 * (f[..., 1] - f[..., 2])], -1)


def palette(im, k=5):
    a = np.asarray(im).reshape(-1, 3)
    q = (a // 24).astype(int)  # 11 levels per channel
    key = q[:, 0] * 144 + q[:, 1] * 12 + q[:, 2]
    out, used = [], np.zeros(len(a), bool)
    for _ in range(k):
        cnt = np.bincount(key[~used], minlength=1728)
        if cnt.max() == 0:
            break
        top = cnt.argmax()
        sel = key == top
        out.append((a[sel].mean(0), sel.sum() / len(a)))
        # also swallow near neighbours so the palette is not 5 shades of the same grey
        lab = to_lab(a[~used].astype(float)); ref = to_lab(out[-1][0][None].astype(float))[0]
        near = np.zeros(len(a), bool); near[~used] = np.linalg.norm(lab - ref, axis=1) < 14
        used |= near | sel
    return out


def compare(style, still):
    ps, pt = palette(style), palette(still)
    lt = to_lab(np.array([c for c, _ in pt]))
    de = []
    for c, w in ps:
        d = np.linalg.norm(lt - to_lab(c[None].astype(float))[0], axis=1).min()
        de.append((d, w))
    pal = sum(d * w for d, w in de) / sum(w for _, w in de)
    lum = abs(np.asarray(style.convert("L")).mean() - np.asarray(still.convert("L")).mean()) / 255
    return pal, lum


def board(style, stills, names, out):
    tw = 180
    ims = [style] + stills
    th = max(round(i.height * tw / i.width) for i in ims)
    cols = min(6, len(ims)); rows = -(-len(ims) // cols)
    sheet = Image.new("RGB", (cols * tw, rows * th), (30, 30, 30))
    for n, im in enumerate(ims):
        sheet.paste(im.resize((tw, round(im.height * tw / im.width))), ((n % cols) * tw, (n // cols) * th))
    sheet.save(out, quality=88)


def run(style_p, still_ps, de_max, lum_max, board_p):
    style = load(style_p); stills = [load(p) for p in still_ps]
    rows = [compare(style, s) for s in stills]
    for p, (pal, lum) in zip(still_ps, rows):
        print(f"{'ok   ' if pal <= de_max and lum <= lum_max else 'DRIFT'} {Path(p).name:28s} palette dE {pal:5.1f}  brightness gap {lum:.2f}")
    med = float(np.median([r[0] for r in rows]))
    ok = med <= de_max and float(np.median([r[1] for r in rows])) <= lum_max
    print(f"median palette dE {med:.1f} (limit {de_max})  ->  {'PASS' if ok else 'DRIFT: the film left its style frame'}")
    if board_p:
        board(style, stills, still_ps, board_p); print("board:", board_p)
    return ok


def selfcheck():
    import tempfile
    d = Path(tempfile.mkdtemp())
    def mk(n, col, dot):
        im = Image.new("RGB", (270, 480), col); px = im.load()
        for x in range(100, 170):
            for y in range(200, 280): px[x, y] = dot
        im.save(d / n); return str(d / n)
    s = mk("s.png", (250, 225, 205), (230, 60, 50))
    good = mk("g.png", (248, 228, 210), (225, 70, 55))
    bad = mk("b.png", (20, 30, 90), (60, 200, 220))
    pg, _ = compare(load(s), load(good)); pb, _ = compare(load(s), load(bad))
    assert pg < 12 < 28 < pb, (pg, pb)
    assert run(s, [good, good], 28, 0.25, str(d / "b.jpg")) is True
    assert run(s, [bad, bad], 28, 0.25, None) is False
    print("selfcheck ok")


if __name__ == "__main__":
    a = sys.argv[1:]
    if "--selfcheck" in a:
        selfcheck(); sys.exit()
    opt = {"--board": None, "--de": 28.0, "--lum": 0.25}
    pos = []
    i = 0
    while i < len(a):
        if a[i] in opt:
            opt[a[i]] = type(opt[a[i]] or "")(a[i + 1]) if a[i] == "--board" else float(a[i + 1]); i += 2
        else:
            pos.append(a[i]); i += 1
    if len(pos) < 2:
        sys.exit(__doc__)
    sys.exit(0 if run(pos[0], pos[1:], opt["--de"], opt["--lum"], opt["--board"]) else 1)
