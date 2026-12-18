#!/usr/bin/env python3
"""gates.py: run every preview gate in parallel in one command, print one table (V13 fast loop).
usage: python gates.py <project dir> [--video out/preview.mp4] [--profile ui-promo] [--expect <s>] [--captions]
       python gates.py --selfcheck
Runs the gates whose inputs exist: mix, motion, smooth, accessibility (+ rhythm, fill, depth with --profile; layout
when out/layout.jsonl exists; sync render with plan.md + words.json; film_lint with src/; plan_check with plan.md +
script.txt). Each gate decodes the video on its own, so running them side by side costs the time of the slowest one.
Writes out/gates.json in the release-gate.json shape, so `repair.py out/gates.json` reads it. Exit 0 = all PASS.
This is the inner loop; release_gate.py on the final render is still the release decision.
Gate renders stay at --scale 0.5: measured on the JARVIS film, a quarter-size copy drops depth_check from 88 % to
63 % camera (fine ground texture vanishes) while saving only a third of render time. 0.25 is for looking (strips).
"""
import argparse
import json
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

S = Path(__file__).resolve().parent


def py(script, *args):
    return [sys.executable, str(S / script), *map(str, args)]


def plan(root, video, profile=None, expect=None, captions=False):
    """[(gate name, command)] for every gate whose inputs exist in the project"""
    root = Path(root)
    words = next((p for p in (root / "public/audio/words.json", root / "words.json") if p.is_file()), None)
    out = [("mix", py("mix_check.py", video, *(["--words", words] if words else []))),
           ("motion", py("motion_check.py", video, *(["--expect", expect] if expect else []))),
           ("smooth", py("smooth_check.py", video)),
           ("accessibility", py("a11y_check.py", video, "--project", root, *(["--words", words] if words else []),
                                *(["--captions"] if captions else [])))]
    if (root / "out/layout.jsonl").is_file():
        out.append(("layout", py("layout_check.py", root / "out/layout.jsonl")))
    if (root / "plan.md").is_file() and words:
        out.append(("sync", py("sync_check.py", "render", root / "plan.md", words, video)))
    if (root / "plan.md").is_file() and (root / "script.txt").is_file():
        out.append(("plan", py("plan_check.py", root / "plan.md", root / "script.txt")))
    if (root / "src").is_dir():
        out.append(("film_lint", py("film_lint.py", root)))
    if profile:
        out += [(g, py(f"{g}_check.py", video, "--profile", profile)) for g in ("rhythm", "fill", "depth")]
    return out


def run_one(cmd, cwd):
    t = time.time()
    r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    text = (r.stdout + r.stderr).strip()
    return {"status": "PASS" if r.returncode == 0 else "FAIL", "seconds": round(time.time() - t, 1),
            "output": text[-4000:]}


def run_all(root, video, workers=4, **kw):
    """workers=4 by default: each gate holds one decoded video, more would thrash a laptop"""
    if not Path(video).is_file():
        return {"gates": {"render": {"status": "FAIL", "output": f"render file is missing: {video}"}}}
    jobs = plan(root, video, **kw)
    with ThreadPoolExecutor(max_workers=workers) as pool:
        done = list(pool.map(lambda job: run_one(job[1], root), jobs))
    return {"gates": {name: res for (name, _), res in zip(jobs, done)}}


def last_line(text):
    lines = [l for l in text.splitlines() if l.strip()]
    return (lines[-1] if lines else "")[:100]


def selfcheck():
    assert [n for n, _ in plan(".", "x.mp4")][:3] == ["mix", "motion", "smooth"]
    assert run_all(Path("."), Path("no-such.mp4"))["gates"]["render"]["status"] == "FAIL"
    assert last_line("a\nPASS: ok\n\n") == "PASS: ok"
    print("PASS gates.py selfcheck")


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    if "--selfcheck" in sys.argv:
        return selfcheck()
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("project")
    ap.add_argument("--video", default="out/preview.mp4")
    ap.add_argument("--profile", choices=["ui-promo"])
    ap.add_argument("--expect", type=float, help="planned length in seconds (motion_check G0)")
    ap.add_argument("--captions", action="store_true", help="the user asked for captions")
    ap.add_argument("--workers", type=int, default=4)
    a = ap.parse_args()
    root = Path(a.project).resolve()
    video = (root / a.video).resolve()
    t = time.time()
    report = run_all(root, video, workers=a.workers, profile=a.profile, expect=a.expect, captions=a.captions)
    (root / "out").mkdir(exist_ok=True)
    (root / "out/gates.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    for name, g in report["gates"].items():
        print(f"{g['status']:4}  {name:13} {g.get('seconds', 0):5.1f}s  {last_line(g['output'])}")
    bad = [n for n, g in report["gates"].items() if g["status"] != "PASS"]
    print(f"{'FAIL: ' + ', '.join(bad) if bad else 'ALL PASS'} in {time.time() - t:.0f}s"
          + (" - next: python repair.py out/gates.json --layout out/layout.jsonl" if bad else ""))
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
