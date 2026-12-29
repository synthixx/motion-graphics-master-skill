"""prep_cut.py: make a storymotion cut-out PNG: cut the background if there is none (rembg), trim to the subject,
downscale (big 2250-3375 px pack PNGs make Remotion slow on a 4 GB GPU).

usage: python prep_cut.py <image> <out.png> [--max 1200] [--hard]   (rembg only needed for images without alpha)
       --hard drops baked-in soft shadows (alpha < 160 → 0): use it for sticker / halftone heroes
       python prep_cut.py --selfcheck
"""
import sys
from pathlib import Path
from PIL import Image


def prep(src: Path, out: Path, mx: int = 1200, hard: bool = False) -> tuple[int, int]:
    im = Image.open(src).convert("RGBA")
    if im.getchannel("A").getextrema()[0] >= 250:  # opaque: cut the subject out
        from rembg import new_session, remove
        im.thumbnail((1600, 1600))
        im = remove(im.convert("RGB"), session=new_session("isnet-general-use")).convert("RGBA")
    if hard:
        im.putalpha(im.getchannel("A").point(lambda v: 255 if v >= 160 else 0))
    a = im.getchannel("A").point(lambda v: 255 if v > 12 else 0)  # ignore near-invisible haze when trimming
    im = im.crop(a.getbbox())
    im.thumbnail((mx, mx), Image.LANCZOS)
    out.parent.mkdir(parents=True, exist_ok=True)
    im.save(out, optimize=True)
    return im.size


if __name__ == "__main__":
    if "--selfcheck" in sys.argv:
        import tempfile
        with tempfile.TemporaryDirectory() as t:
            src = Path(t) / "a.png"
            im = Image.new("RGBA", (3000, 3000), (0, 0, 0, 0)); im.paste((255, 0, 0, 255), (1000, 1200, 2000, 1800)); im.save(src)
            assert prep(src, Path(t) / "b.png", 500) == (500, 300)
        print("selfcheck ok"); sys.exit()
    a = sys.argv[1:]
    mx = int(a[a.index("--max") + 1]) if "--max" in a else 1200
    print(prep(Path(a[0]), Path(a[1]), mx, "--hard" in a))
