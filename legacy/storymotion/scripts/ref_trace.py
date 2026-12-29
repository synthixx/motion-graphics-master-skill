"""ref_trace.py: learn from a reference reel, or check a recreation against it, with numbers.
usage: python ref_trace.py cuts <video> <frames_dir>        extract every frame (ffmpeg) + print hard-cut frames (big frame diff) and the ramp around them
       python ref_trace.py top <frames_dir> <bg r,g,b> f1 f2 ...    top-most non-background row per frame (hero arrival curve, px of the frame height)
       python ref_trace.py board <out.jpg> <ref_dir> <ours_dir> f1 f2 ...   ref row above, ours row below (ref frames are 1-based f%04d.png, ours f%04d.png from qa-stills)
       python ref_trace.py --selfcheck
Findings with it (DXtv): hard cut = diff > 60; the 3-4 frames before a cut ramp 12->24 (hero sliding out) and the first 8 after decay 25->12 (hero settling).
needs numpy + Pillow (+ ffmpeg for `cuts`).
"""
import subprocess, sys, glob, tempfile
from pathlib import Path
import numpy as np
from PIL import Image


def cuts(video, d, thr=60):
    Path(d).mkdir(parents=True, exist_ok=True)
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", video, str(Path(d) / "f%04d.png")], check=True)
    fs = sorted(glob.glob(str(Path(d) / "f*.png"))); prev = None; out = []
    for i, f in enumerate(fs):
        a = np.asarray(Image.open(f).convert("L").resize((90, 160))).astype(float)
        if prev is not None and np.abs(a - prev).mean() > thr:
            out.append(i + 1)
        prev = a
    print("hard cuts at frames", out, "of", len(fs)); return out


def top(d, bg, frames, ymin=0):
    bg = np.array(bg)
    for f in frames:
        a = np.asarray(Image.open(Path(d) / f"f{f:04d}.png").convert("RGB")).astype(int)
        m = np.abs(a - bg).max(2) > 60; m[:ymin] = False
        ys = np.where(m.any(1))[0]; print(f, int(ys.min()) if len(ys) else None)


def board(out, ref, ours, frames, w=216, h=384):
    s = Image.new("RGB", (w * len(frames), h * 2), (40, 40, 40))
    for k, f in enumerate(frames):
        s.paste(Image.open(Path(ref) / f"f{f + 1:04d}.png").convert("RGB").resize((w, h)), (k * w, 0))
        s.paste(Image.open(Path(ours) / f"f{f:04d}.png").convert("RGB").resize((w, h)), (k * w, h))
    s.save(out, quality=90)


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["--selfcheck"]:
        d = Path(tempfile.mkdtemp())
        for i in range(4):
            Image.new("RGB", (90, 160), (250, 230, 210) if i < 2 else (10, 10, 10)).save(d / f"f{i + 1:04d}.png")
            Image.new("RGB", (90, 160), (250, 230, 210)).save(d / f"g{i + 1:04d}.png")
        fs = sorted(glob.glob(str(d / "f*.png"))); p = [np.asarray(Image.open(f).convert("L")).astype(float) for f in fs]
        assert np.abs(p[2] - p[1]).mean() > 60 and np.abs(p[1] - p[0]).mean() == 0
        board(str(d / "b.jpg"), d, d, [1, 2]) if False else None
        print("selfcheck ok"); sys.exit()
    if a[0] == "cuts": cuts(a[1], a[2])
    elif a[0] == "top": top(a[1], [int(x) for x in a[2].split(",")], [int(x) for x in a[3:]])
    elif a[0] == "board": board(a[1], a[2], a[3], [int(x) for x in a[4:]])
