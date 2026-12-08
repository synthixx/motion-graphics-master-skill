"""sheet.py: one labelled contact sheet from <project>/out/qa/f*.png (look at this ONE image per QA pass).
usage: python sheet.py <project dir> [--cols 9] [--w 240]      (needs Pillow: `pip install pillow` or `uv run --with pillow`)
Labels each still "S<n> f<frame>" using public/audio/words.json; writes <project>/out/sheet.jpg.
"""
import argparse, json, re
from pathlib import Path
from PIL import Image, ImageDraw

ap = argparse.ArgumentParser(); ap.add_argument("dir"); ap.add_argument("--cols", type=int, default=9); ap.add_argument("--w", type=int, default=240)
a = ap.parse_args()
p = Path(a.dir)
lines = json.loads((p / "public/audio/words.json").read_text(encoding="utf-8"))["lines"]
fps = int(re.search(r"FPS = (\d+)", (p / "src/timeline.ts").read_text(encoding="utf-8")).group(1))
files = sorted((p / "out/qa").glob("f*.png"))
assert files, "no stills in out/qa: run `node qa-stills.mjs` first"
first = Image.open(files[0]); h = round(a.w * first.height / first.width)
rows = (len(files) + a.cols - 1) // a.cols
sheet = Image.new("RGB", (a.w * a.cols, (h + 26) * rows), "#202020")
d = ImageDraw.Draw(sheet)
for i, f in enumerate(files):
    fr = int(f.stem[1:])
    s = sum(1 for l in lines if l["start"] * fps <= fr) or 1
    x, y = (i % a.cols) * a.w, (i // a.cols) * (h + 26)
    sheet.paste(Image.open(f).convert("RGB").resize((a.w, h)), (x, y + 26))
    d.text((x + 6, y + 6), f"S{s}  f{fr}", fill="#ffd060")
sheet.save(p / "out/sheet.jpg", quality=88)
print(f"{p / 'out/sheet.jpg'}: {len(files)} stills")
