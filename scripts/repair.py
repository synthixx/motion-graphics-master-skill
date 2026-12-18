"""repair.py: turn failed gates into a repair ledger, then fix only what failed (V12).
usage: python repair.py release-gate.json [--layout out/layout.jsonl] [--ledger repair.json] [--fps 30]
       python repair.py --selfcheck
Each FAIL gate (and each layout_check defect) becomes a defect: gate · kind · where (seconds and frames) · the fix
recipe. Every run appends a round to the ledger and names what the last round fixed. Exit 0 = clean, 1 = fix the
listed defects in the code for those frames, re-render, re-run the gates and this script; 2 = a third round still has
defects: stop repairing and tell the owner what remains (two blind rounds are the limit, more is thrashing).
"""
import json, re, sys
from pathlib import Path

MAX_ROUNDS = 2
# (gate, words in its failure, kind, fix) in match order; the fixes are what worked on the measured films
RECIPES = [
    ("rhythm", "still", "still", "the frame stops: float the camera (26-30 px on a 47-61 f period) or put a sub-beat in the hold"),
    ("rhythm", "hold", "hold", "a held frame is past the limit: give it a beat (word swap, cursor move, count-up) or cut it to reading time"),
    ("rhythm", "cold cut", "cuts", "replace a cold cut with a handoff or morph, or hide it inside a fast move"),
    ("rhythm", "fps", "fps", "render at the profile fps (new_project.py --profile)"),
    ("fill", "fill", "fill", "the hero is small on an empty frame: scale it to >= 60 % of the width or push the camera in"),
    ("depth", "camera", "camera", "the world never moves: keep it on <Camera> and drift or travel through these times"),
    ("depth", "parallax", "parallax", "everything on one plane: split ground / headline / UI onto planes (depth 0.3 / 0.2 / 1.0)"),
    ("audio_mix", "peak", "peak", "true peak too hot: lower the music (0.72) and SFX (x0.85), keep the limiter at -1 dBTP"),
    ("audio_mix", "lufs", "loudness", "loudness off target: scale the whole mix to -14 LUFS, do not boost single SFX"),
    ("accessibility", "flash", "flash", "more than 3 flashes in 1 s: slow or soften the flashes in these seconds"),
    ("accessibility", "caption", "captions", "the user asked for captions (--captions): add <Captions> (captions.tsx) or an .srt"),
    ("sync", "", "sync", "an event misses its word: move it to the word time in words.json (sync_check.py lists them)"),
]
LAYOUT = {"overflow": "keep it inside the frame, or tag an intended crop qa(id, kind, true)",
          "text-clipped": "the box is smaller than its text: widen the box or shorten the words, never shrink below the type floor",
          "safe-area": "move it inside the platform safe box (9x16: top 6 %, bottom 16 %, left 5 %, right 12 %)",
          "collision": "separate them in space or in time; the focal keeps its place"}
SECS = re.compile(r"(\d+(?:\.\d+)?)s\b")


def _ranges(times, gap=0.75):
    out = []
    for t in sorted(times):
        if out and t - out[-1][1] <= gap:
            out[-1][1] = t
        else:
            out.append([t, t])
    return out


def frames(at, fps):
    return ", ".join(f"{round(a * fps)}" if a == b else f"{round(a * fps)}-{round(b * fps)}" for a, b in at)


def parse(report, fps):
    """FAIL gates of a release-gate.json report → defects [{gate, kind, msg, fix, at}]"""
    out = []
    for gate, g in report.get("gates", {}).items():
        if g.get("status") != "FAIL":
            continue
        text = g.get("output", "")
        at = _ranges([float(x) for ln in text.splitlines() if " at:" in ln for x in SECS.findall(ln.split(" at:", 1)[1])])
        fails = [m.strip() for ln in text.splitlines() if ln.startswith("FAIL") for m in ln.split(":", 1)[-1].split(";") if m.strip()]
        fails = fails or [text.strip().splitlines()[-1] if text.strip() else "failed"]
        for msg in fails:
            hit = next((r for r in RECIPES if r[0] == gate and r[1] in msg.lower()), None)
            out.append({"gate": gate, "kind": hit[2] if hit else "other", "msg": msg,
                        "fix": hit[3] if hit else "read the gate output and fix the cause, not the number", "at": at})
    return out


def layout_defects(rows, fps):
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import layout_check
    return [{"gate": "layout", "kind": d["type"], "msg": d["msg"], "fix": LAYOUT.get(d["type"], ""),
             "at": [[d["from"] / fps, d["to"] / fps]]} for d in layout_check.defects(rows, layout_check.profile_of(rows))]


def step(ledger_path, defects):
    """append a round; (exit code, ledger)"""
    led = json.loads(ledger_path.read_text(encoding="utf-8")) if ledger_path.exists() else {"rounds": []}
    keys = lambda ds: {f"{d['gate']}:{d['kind']}" for d in ds}
    before = led["rounds"][-1]["defects"] if led["rounds"] else []
    tried = sum(1 for r in led["rounds"] if r["defects"])
    status = "clean" if not defects else "escalate" if tried >= MAX_ROUNDS else "repair"
    led["rounds"].append({"round": len(led["rounds"]) + 1, "status": status, "defects": defects,
                          "fixed": sorted(keys(before) - keys(defects))})
    ledger_path.write_text(json.dumps(led, indent=1), encoding="utf-8")
    return {"clean": 0, "repair": 1, "escalate": 2}[status], led


def selfcheck():
    rep = {"gates": {"rhythm": {"status": "FAIL", "output": "FAIL [ui-promo]: longest hold 3.2s > 0.7s"},
                     "depth": {"status": "PASS", "output": ""}}}
    d = parse(rep, 30)
    assert [x["kind"] for x in d] == ["hold"], d
    assert frames(_ranges([1.0, 1.5, 7.0]), 30) == "30-45, 210"
    import tempfile
    with tempfile.TemporaryDirectory() as t:
        p = Path(t) / "r.json"
        assert [step(p, d)[0] for _ in range(3)] == [1, 1, 2]
    print("selfcheck ok")


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    if "--selfcheck" in sys.argv:
        return selfcheck()
    args = sys.argv[1:]
    opt = lambda k, dflt: args[args.index(k) + 1] if k in args else dflt
    fps = float(opt("--fps", 30))
    rep = Path(args[0])
    defects = parse(json.loads(rep.read_text(encoding="utf-8")), fps)
    lay = opt("--layout", None)
    if lay and Path(lay).exists():
        rows = [json.loads(l) for l in Path(lay).read_text(encoding="utf-8").splitlines() if l.strip()]
        defects += layout_defects(rows, fps)
    code, led = step(Path(opt("--ledger", rep.with_name("repair.json"))), defects)
    r = led["rounds"][-1]
    print(f"round {r['round']} · {len(defects)} defect(s)" + (f" · fixed since last round: {', '.join(r['fixed'])}" if r["fixed"] else ""))
    for d in defects:
        where = f" @ {', '.join(f'{a:.1f}-{b:.1f}s' for a, b in d['at'])} (frames {frames(d['at'], fps)})" if d["at"] else ""
        print(f"- {d['gate']}:{d['kind']}{where}: {d['msg']}\n    fix: {d['fix']}")
    print({0: "CLEAN", 1: "REPAIR: fix only these, re-render, re-run the gates and repair.py",
           2: f"ESCALATE: {MAX_ROUNDS} repair rounds did not clear it; stop and tell the owner what remains"}[code])
    sys.exit(code)


if __name__ == "__main__":
    main()
