"""est_timing.py: placeholder words.json from script.txt when there is no voice yet (~2.6 words/s, 0.25 s between lines).
usage: python est_timing.py script.txt -o words.json [--wps 2.6]     |     python est_timing.py --selfcheck
shortcut: even spacing per word; replace with the real voice's words.json before final timing.
"""
import argparse, json, re, sys
from pathlib import Path


def estimate(lines, wps=2.6, gap=0.25):
    words, out, t = [], [], 0.0
    for line in lines:
        toks = [re.sub(r"[^\w\-'%$.,]", "", w).strip(".,") for w in line.split()]
        toks = [w for w in toks if w]
        start = t
        for w in toks:
            words.append({"text": w, "start": round(t, 3), "end": round(t + 1 / wps, 3)}); t += 1 / wps
        out.append({"text": line, "start": round(start, 3), "end": round(t, 3)}); t += gap
    return {"words": words, "lines": out, "estimated": True}


if __name__ == "__main__":
    if "--selfcheck" in sys.argv:
        d = estimate(["Hello big world.", "Second line!"], wps=2)
        assert [w["text"] for w in d["words"]] == ["Hello", "big", "world", "Second", "line"] and d["lines"][1]["start"] == 1.75, d
        print("selfcheck ok"); sys.exit()
    ap = argparse.ArgumentParser(); ap.add_argument("script"); ap.add_argument("-o", required=True); ap.add_argument("--wps", type=float, default=2.6)
    a = ap.parse_args()
    lines = [l.strip() for l in Path(a.script).read_text(encoding="utf-8").splitlines() if l.strip()]
    d = estimate(lines, a.wps)
    Path(a.o).write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{len(lines)} lines, {d['lines'][-1]['end']:.1f} s (estimated)")
