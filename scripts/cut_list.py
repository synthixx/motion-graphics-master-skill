"""cut_list.py: raw talking-head transcript (source time) + a cut list -> edit-timeline words.json + cuts.json.

usage: python cut_list.py raw_words.json cuts.txt -o <out dir>      (then: new_project.py <dir> --words <out>/words.json)
       python cut_list.py --selfcheck
raw_words.json: {"words":[{text,start,end}]} from faster-whisper on the raw clip (word timestamps).
cuts.txt: one kept span per line, "start end text shown" (seconds in the SOURCE), in edit order. Lines starting # ignored.
Writes words.json ({words, lines}, edit time: one line per kept span, so L[i]/LE[i]/wf work) and cuts.json
([{src, dur, at}] for assets/kit/before-after.tsx).
"""
import argparse, json, sys, tempfile
from pathlib import Path


def build(raw, cuts, fix=None):
    fix = fix or {}
    words, lines, out, t = [], [], [], 0.0
    for s, e, text in cuts:
        out.append({"src": s, "dur": round(e - s, 3), "at": round(t, 3)})
        for w in raw:
            dur, ov = w["end"] - w["start"], min(w["end"], e) - max(w["start"], s)
            # keep: most of the word is inside, a zero-length word starts inside, or a mistimed long word ends inside
            inside = (ov > 0.5 * dur) if dur > 0.02 else (s <= w["start"] < e)
            if inside or (ov > 0.15 and w["end"] <= e):
                txt = w["text"].strip(" ,.!?").strip()
                words.append({"text": fix.get(txt.lower(), txt), "start": round(t + max(0, w["start"] - s), 3), "end": round(t + min(e, w["end"]) - s, 3)})
        lines.append({"text": text, "start": round(t, 3), "end": round(t + e - s, 3)})
        t += e - s
    return {"words": words, "lines": lines}, out


def parse(txt):
    rows = []
    for ln in txt.splitlines():
        if ln.strip() and not ln.lstrip().startswith("#"):
            a, b, *rest = ln.split(maxsplit=2)
            assert float(b) > float(a), f"end before start: {ln}"
            rows.append((float(a), float(b), rest[0] if rest else ""))
    return rows


def selfcheck():
    raw = [{"text": "Hi,", "start": 1.0, "end": 1.4}, {"text": "um", "start": 2.0, "end": 2.3}, {"text": "we", "start": 3.0, "end": 5.0},
           {"text": "build", "start": 5.0, "end": 5.4}, {"text": "agents.", "start": 5.4, "end": 5.4}]
    w, c = build(raw, parse("0.9 1.5 Hi\n4.8 5.6 we build agents"))
    assert [x["text"] for x in w["words"]] == ["Hi", "we", "build", "agents"], w
    assert c[1]["at"] == 0.6 and w["lines"][1]["start"] == 0.6 and w["words"][1]["start"] == 0.6
    print("selfcheck ok")


if __name__ == "__main__":
    if "--selfcheck" in sys.argv:
        selfcheck(); sys.exit()
    ap = argparse.ArgumentParser()
    ap.add_argument("raw"); ap.add_argument("cuts"); ap.add_argument("-o", "--out", required=True)
    ap.add_argument("--fix", default="{}", help='JSON map of ASR misspellings, e.g. {"jhon":"John"}')
    a = ap.parse_args()
    wj, cj = build(json.load(open(a.raw, encoding="utf-8"))["words"], parse(Path(a.cuts).read_text(encoding="utf-8")), json.loads(a.fix))
    o = Path(a.out); o.mkdir(parents=True, exist_ok=True)
    json.dump(wj, open(o / "words.json", "w", encoding="utf-8"), indent=1)
    json.dump(cj, open(o / "cuts.json", "w"), indent=1)
    print(f"{len(wj['words'])} words, {len(cj)} cuts, edit {wj['lines'][-1]['end']:.2f}s")
