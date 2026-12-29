"""split_sheet.py: cut an AI "asset sheet" (many items on one flat background) into separate storymotion cut-outs.

usage: python split_sheet.py <sheet.png|jpg> <out_dir> [--names a,b,c] [--key] [--gap 0.012] [--hard] [--max 1200] [--holes name,name]
  --names  file names in the prompt's item order (left→right, top→bottom); default 01, 02, ...
  --key    colour-key alpha only (no rembg): faster, fine for hard-edged objects
  --gap    closing radius as a fraction of the sheet size: bigger joins parts of one item, smaller splits touching items
  writes <out_dir>/<name>.png (trimmed, ≤ --max px) + <out_dir>/index.jpg (numbered contact sheet)
       python split_sheet.py --selfcheck
"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi

sys.path.insert(0, str(Path(__file__).parent))
from prep_cut import prep  # noqa: E402


def items(sheet: Image.Image, gap: float) -> list[tuple[int, int, int, int]]:
    """Boxes of the items, ordered in reading order."""
    a = np.asarray(sheet.convert("RGB")).astype(np.int16)
    border = np.concatenate([a[:4].reshape(-1, 3), a[-4:].reshape(-1, 3), a[:, :4].reshape(-1, 3), a[:, -4:].reshape(-1, 3)])
    bg = np.median(border, axis=0)
    fg = np.abs(a - bg).max(axis=2) > 28  # tolerant of AI-noise in the "flat" background
    r = max(2, int(gap * max(a.shape[:2])))
    fg = ndi.binary_closing(ndi.binary_opening(fg, iterations=2), iterations=r)
    lab, n = ndi.label(fg)
    min_area = a.shape[0] * a.shape[1] * 0.002
    boxes = [(s[1].start, s[0].start, s[1].stop, s[0].stop) for i, s in enumerate(ndi.find_objects(lab))
             if (lab[s] == i + 1).sum() >= min_area]
    # reading order: group into rows by centre y (row height ≈ median item height), then left → right
    h = np.median([b[3] - b[1] for b in boxes]) if boxes else 1
    return sorted(boxes, key=lambda b: (round(((b[1] + b[3]) / 2) / h), b[0]))


def split(src: Path, out: Path, names: list[str] | None = None, key: bool = False, gap: float = 0.012,
          hard: bool = False, mx: int = 1200, holes: tuple = ()) -> list[Path]:
    sheet = Image.open(src).convert("RGB")
    boxes = items(sheet, gap)
    out.mkdir(parents=True, exist_ok=True)
    a = np.asarray(sheet).astype(np.int16)
    bg = np.median(np.concatenate([a[:4].reshape(-1, 3), a[-4:].reshape(-1, 3)]), axis=0)
    files = []
    for i, (x0, y0, x1, y1) in enumerate(boxes):
        p = 0.03 * max(sheet.size)  # pad so rembg sees the edges
        box = (int(max(0, x0 - p)), int(max(0, y0 - p)), int(min(sheet.width, x1 + p)), int(min(sheet.height, y1 + p)))
        crop = sheet.crop(box).convert("RGBA")
        if key:  # soft colour key: distance from bg 20→60 maps to alpha 0→255
            d = np.abs(np.asarray(crop)[..., :3].astype(np.int16) - bg).max(axis=2)
            al = np.clip((d - 20) * 255 / 40, 0, 255)
            lab, _ = ndi.label(d < 30)  # background = only the near-bg area connected to the crop edge: white faces / screens INSIDE an item stay opaque
            edge = np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))
            name = names[i] if names and i < len(names) else f"{i + 1:02d}"
            if name not in holes:  # --holes a,b: items with see-through openings (frames, rings): plain colour key so the opening goes transparent
                al = np.where(np.isin(lab, edge[edge > 0]), al, 255)
            sl, ns = ndi.label(al > 20)  # drop slivers of neighbouring items (< 12 % of the biggest part)
            if ns > 1:
                sz = ndi.sum(al > 20, sl, range(1, ns + 1)); al = np.where(np.isin(sl, 1 + np.where(sz >= 0.12 * sz.max())[0]), al, 0)
            crop.putalpha(Image.fromarray(al.astype(np.uint8)))
        name = names[i] if names and i < len(names) else f"{i + 1:02d}"
        tmp = out / f"_{name}.png"
        crop.save(tmp)
        files.append(out / f"{name}.png")
        prep(tmp, files[-1], mx, hard)  # opaque crop → rembg; keyed crop already has alpha → just trim + downscale
        tmp.unlink()
    if names and len(names) != len(boxes):
        print(f"WARNING: {len(boxes)} items found, {len(names)} names given: check index.jpg")
    # contact sheet with numbers so names can be checked against the prompt order
    th = [Image.open(f).convert("RGBA") for f in files]
    W = 260
    board = Image.new("RGB", (W * max(1, len(th)), W + 30), (40, 40, 40))
    d = ImageDraw.Draw(board)
    for i, t in enumerate(th):
        t.thumbnail((W - 20, W - 20))
        board.paste(t, (i * W + 10, 10), t)
        d.text((i * W + 10, W + 8), f"{i + 1} {files[i].stem}", fill=(255, 255, 255))
    board.save(out / "index.jpg", quality=88)
    return files


if __name__ == "__main__":
    if "--selfcheck" in sys.argv:
        import tempfile
        with tempfile.TemporaryDirectory() as t:
            im = Image.new("RGB", (900, 600), (232, 232, 232)); dr = ImageDraw.Draw(im)
            dr.ellipse((60, 60, 240, 240), fill=(200, 40, 40))       # row 1, left
            dr.rectangle((600, 80, 820, 220), fill=(30, 60, 160))    # row 1, right
            dr.polygon([(450, 360), (360, 540), (540, 540)], fill=(20, 140, 60))  # row 2
            im.save(Path(t) / "s.png")
            fs = split(Path(t) / "s.png", Path(t) / "o", ["dot", "box", "tri"], key=True)
            sz = [Image.open(f).size for f in fs]
            assert [f.stem for f in fs] == ["dot", "box", "tri"] and abs(sz[0][0] - 181) <= 3 and abs(sz[1][0] - 221) <= 3, sz
            assert (Path(t) / "o/index.jpg").exists()
        print("selfcheck ok"); sys.exit()
    a = sys.argv[1:]
    opt = lambda k, d: a[a.index(k) + 1] if k in a else d  # noqa: E731
    fs = split(Path(a[0]), Path(a[1]), opt("--names", "").split(",") if "--names" in a else None, "--key" in a,
               float(opt("--gap", 0.012)), "--hard" in a, int(opt("--max", 1200)), tuple(opt("--holes", "").split(",")))
    print(f"{len(fs)} cut-outs -> {a[1]} (check index.jpg)")
