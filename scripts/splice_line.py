"""Replace one line of vo.wav/words.json with a re-generated take (your TTS run on that single line).
usage: python splice_line.py <line index 0-based> <dir with the new one-line vo.wav + words.json>  (copy this file next to vo.wav first)
Writes vo.wav + words.json in place (old ones kept as vo_prev.wav / words_prev.json)."""
import json, shutil, sys
from pathlib import Path
import numpy as np, soundfile as sf

here = Path(__file__).parent
i, nd = int(sys.argv[1]), Path(sys.argv[2])
x, sr = sf.read(here / "vo.wav")
old = json.loads((here / "words.json").read_text(encoding="utf-8"))
y, sr2 = sf.read(nd / "vo.wav")
assert sr == sr2, "sample rates differ"
new = json.loads((nd / "words.json").read_text(encoding="utf-8"))
s, e = old["lines"][i]["start"], old["lines"][i]["end"]
ns, ne = new["lines"][0]["start"], len(y) / sr  # keep the whole take: whisper ends the line before the last word decays
seg = y[int(ns * sr):int(ne * sr)].copy()
k = int(0.008 * sr)  # 8 ms fades so the joins can't click
seg[:k] *= np.linspace(0, 1, k); seg[-k:] *= np.linspace(1, 0, k)
tail = x[int(e * sr):].copy()
if i + 1 < len(old["lines"]):  # the gap before the next line is silence; the old take's cut-off tail can sit there
    tail[:max(0, int((old["lines"][i + 1]["start"] - e - 0.02) * sr))] = 0
out = np.concatenate([x[:int(s * sr)], seg, tail])
delta = len(seg) / sr - (e - s)

def shift(items, lo, hi, by):
    return [dict(w, start=round(w["start"] + by, 3), end=round(w["end"] + by, 3)) if lo <= w["start"] < hi else w for w in items]

line_words = [dict(w, start=round(w["start"] - ns + s, 3), end=round(w["end"] - ns + s, 3)) for w in new["words"]]
words = [w for w in old["words"] if w["start"] < s - 1e-3] + line_words + shift([w for w in old["words"] if i + 1 < len(old["lines"]) and w["start"] >= old["lines"][i + 1]["start"] - 1e-3], -1, 1e9, delta)
lines = [dict(l) for l in old["lines"]]
lines[i] = dict(lines[i], start=round(s, 3), end=round(s + len(seg) / sr, 3))
lines = lines[:i + 1] + shift(lines[i + 1:], -1, 1e9, delta)
assert len(lines) == len(old["lines"]) and all(a["end"] <= b["start"] + 1e-3 for a, b in zip(lines, lines[1:])), "line order broken"
shutil.copy(here / "vo.wav", here / "vo_prev.wav"); shutil.copy(here / "words.json", here / "words_prev.json")
sf.write(here / "vo.wav", out, sr)
(here / "words.json").write_text(json.dumps({**old, "words": words, "lines": lines}, ensure_ascii=False, indent=1), encoding="utf-8")
print(f"line {i}: {e - s:.2f}s -> {len(seg) / sr:.2f}s, total {len(out) / sr:.2f}s, {len(words)} words")
