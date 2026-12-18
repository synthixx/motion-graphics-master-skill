"""layout_check.py: catch broken composition in the RENDERED frames (V12): things that leave the frame by accident,
cut-off text, text in the platform's UI zone, text on text, captions or badges covering the focal object.

usage: python layout_check.py out/layout.jsonl [--profile 9x16|16x9|1x1] [--json]
       python layout_check.py --selfcheck
Input: one JSON object per sampled frame, written by `node qa-layout.mjs` (kit `qa()` tags + `<QAProbe/>` measure the
real DOM boxes in Chrome while Remotion renders, after camera transforms):
  {"frame": 120, "w": 1080, "h": 1920, "boxes": [{"id","kind","x","y","w","h","vis","crop","clippedText"}]}
kind: text | caption | focal | ui | badge | cursor. vis = visible fraction inside the frame and every clipping ancestor.
crop = the element was tagged `qa(id, kind, 'intended')` (or sits inside one): a deliberate cinematic crop or a focal
in transit (camera move), never a defect, and nothing "covers" it. A box wholly off screen (vis < 2 %) is ignored.
Defects: overflow (vis < 0.98, not intended) · text-clipped (text wider than its own box) · safe-area (text/caption
inside the platform UI margins) · collision (text on text > 4 % of the smaller box, caption on focal > 12 % of the
focal, a badge more than half on the focal) · cursor-always (V13: a cursor visible in > 50 % of the sampled frames;
it comes in for the shot where it acts, then leaves). The cursor may touch what it clicks. Exit 1 on any defect.
"""
import argparse
import json
import sys
from pathlib import Path

# fraction of width/height kept clear of platform UI (TikTok/Reels: caption + buttons bottom, action rail right)
SAFE = {"9x16": {"top": 0.06, "bottom": 0.16, "left": 0.05, "right": 0.12},
        "16x9": {"top": 0.05, "bottom": 0.05, "left": 0.05, "right": 0.05},
        "1x1": {"top": 0.05, "bottom": 0.08, "left": 0.05, "right": 0.05}}
TEXT = {"text", "caption"}

CURSOR_MAX = 0.5  # V13: share of sampled frames a cursor may be visible in


def _area(b):
    return max(0.0, b["w"]) * max(0.0, b["h"])


def _inter(a, b):
    w = min(a["x"] + a["w"], b["x"] + b["w"]) - max(a["x"], b["x"])
    h = min(a["y"] + a["h"], b["y"] + b["h"]) - max(a["y"], b["y"])
    return max(0.0, w) * max(0.0, h)


def frame_defects(fr, profile):
    W, H, out = fr["w"], fr["h"], []
    # a box wholly off screen is not seen (vis < 2 %): nothing to judge
    boxes = [b for b in fr.get("boxes", []) if _area(b) > 0 and b.get("vis", 1.0) >= 0.02]
    m = SAFE.get(profile, SAFE["16x9"])
    for b in boxes:
        if b.get("crop"):
            continue
        if b["kind"] != "cursor" and b.get("vis", 1.0) < 0.98:
            out.append(("overflow", (b["id"],), f"{b['id']} is {100 * (1 - b['vis']):.0f}% cut off (frame edge or a clipping parent)"))
        if b["kind"] in TEXT and b.get("clippedText"):
            out.append(("text-clipped", (b["id"],), f"{b['id']}: the text is wider than its box and is cut"))
        if b["kind"] in TEXT and (b["x"] < m["left"] * W - 1 or b["y"] < m["top"] * H - 1
                                  or b["x"] + b["w"] > (1 - m["right"]) * W + 1 or b["y"] + b["h"] > (1 - m["bottom"]) * H + 1):
            out.append(("safe-area", (b["id"],), f"{b['id']} sits in the {profile} platform UI margin"))
    for i, a in enumerate(boxes):
        for b in boxes[i + 1:]:
            ov = _inter(a, b)
            if ov <= 0:
                continue
            ka, kb = a["kind"], b["kind"]
            pair = tuple(sorted((a["id"], b["id"])))
            if ka in TEXT and kb in TEXT and ov > 0.04 * min(_area(a), _area(b)):
                out.append(("collision", pair, f"text {a['id']} overlaps text {b['id']}"))
            for x, y in ((a, b), (b, a)):
                if x.get("crop"):  # a focal crossing the frame is in transit; covers are judged once it settles
                    continue
                if x["kind"] == "focal" and y["kind"] == "caption" and ov > 0.12 * _area(x):
                    out.append(("collision", pair, f"caption {y['id']} covers the focal {x['id']}"))
                if x["kind"] == "focal" and y["kind"] == "badge" and ov > 0.5 * _area(y):
                    out.append(("collision", pair, f"badge {y['id']} covers the focal {x['id']}"))
    return out


def defects(frames, profile):
    """defects grouped into frame ranges: [{type, ids, msg, from, to, frames}]"""
    groups = {}
    for fr in sorted(frames, key=lambda f: f["frame"]):
        for typ, ids, msg in frame_defects(fr, profile):
            g = groups.setdefault((typ, ids), {"type": typ, "ids": list(ids), "msg": msg, "frames": []})
            g["frames"].append(fr["frame"])
    out = []
    for g in groups.values():
        g["from"], g["to"] = g["frames"][0], g["frames"][-1]
        out.append(g)
    seen = [fr["frame"] for fr in frames if any(b["kind"] == "cursor" and _area(b) > 0 and b.get("vis", 1.0) >= 0.02
                                                 and b.get("op", 1.0) > 0.05 for b in fr.get("boxes", []))]
    if len(frames) >= 4 and len(seen) > CURSOR_MAX * len(frames):
        out.append({"type": "cursor-always", "ids": ["cursor"], "frames": seen, "from": seen[0], "to": seen[-1],
                    "msg": f"a cursor is on screen in {100 * len(seen) / len(frames):.0f}% of the film (max {100 * CURSOR_MAX:.0f}%): "
                           "it enters for the shot where it clicks, drags or types, then leaves"})
    return sorted(out, key=lambda g: (g["from"], g["type"]))


def profile_of(frames):
    if not frames:
        return "16x9"
    r = frames[0]["w"] / frames[0]["h"]
    return "9x16" if r < 0.8 else "1x1" if r < 1.2 else "16x9"


def selfcheck():
    f = {"frame": 0, "w": 1080, "h": 1920, "boxes": [
        {"id": "a", "kind": "text", "x": 100, "y": 300, "w": 600, "h": 100, "vis": 1},
        {"id": "b", "kind": "text", "x": 300, "y": 320, "w": 600, "h": 100, "vis": 1}]}
    assert [d["type"] for d in defects([f], "9x16")] == ["collision"]
    assert profile_of([f]) == "9x16"
    print("selfcheck ok")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("layout", nargs="?")
    ap.add_argument("--profile", choices=sorted(SAFE))
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--selfcheck", action="store_true")
    a = ap.parse_args()
    if a.selfcheck:
        return selfcheck()
    if not a.layout:
        ap.error("give out/layout.jsonl (node qa-layout.mjs writes it)")
    frames = [json.loads(l) for l in Path(a.layout).read_text(encoding="utf-8").splitlines() if l.strip()]
    prof = a.profile or profile_of(frames)
    tagged = sum(len(f.get("boxes", [])) for f in frames)
    ds = defects(frames, prof)
    if a.json:
        print(json.dumps({"profile": prof, "frames": len(frames), "boxes": tagged, "defects": ds}, indent=1))
    else:
        print(f"{len(frames)} frames · {tagged} tagged boxes · profile {prof}")
        if not tagged:
            print("WARN no qa() tags: tag headlines, captions, the focal object and UI parts with qa(id, kind)")
        for d in ds:
            print(f"FAIL {d['type']:12s} f{d['from']}-{d['to']}  {d['msg']}")
        print("PASS" if not ds else "FAIL")
    sys.exit(1 if ds else 0)


if __name__ == "__main__":
    main()
