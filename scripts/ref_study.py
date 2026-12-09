"""ref_study.py: measure a reference video so a style is learned from numbers + pictures, not from memory.

usage: python ref_study.py ref.mp4 [-o study]            → study/<name>/{sheet.jpg, strip.jpg, numbers.json, notes.md}
       python ref_study.py --merge study -o STYLE_PROFILE.md   → medians of every studied reference + the profile template
       python ref_study.py --selfcheck
Needs ffmpeg, numpy, Pillow (`uv run --with numpy --with pillow python ref_study.py …`).
Measures: length, size, fps, hard cuts and shot lengths, how much of the frame moves (and how often it holds still),
dominant colours, loudness, and transient density (SFX/hits per second). Then LOOK at sheet.jpg (1 frame/s) and
strip.jpg (first 3 s at 10 fps) and write the qualitative half of notes.md yourself. Study only: never reuse the
reference's footage, music, logos or exact layout in a video.
"""
import argparse, json, re, statistics, subprocess, sys, tempfile
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
from mix_check import measure  # noqa: E402  (same folder)


def ff(*a, **kw):
    return subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-loglevel", "error", *a], capture_output=True, check=True, **kw)


def probe(p):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height,r_frame_rate:format=duration",
                        "-of", "json", p], capture_output=True, text=True, check=True)
    d = json.loads(r.stdout)
    n, dd = d["streams"][0]["r_frame_rate"].split("/")
    return float(d["format"]["duration"]), d["streams"][0]["width"], d["streams"][0]["height"], round(int(n) / int(dd), 2)


def cuts(p, thr=0.3):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", p, "-vf", f"select='gt(scene,{thr})',showinfo", "-an", "-f", "null", "-"],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    return [float(x) for x in re.findall(r"pts_time:([\d.]+)", r.stderr)]


def motion(p, fps=10, size=64):
    raw = ff("-i", p, "-vf", f"fps={fps},scale={size}:{size},format=gray", "-f", "rawvideo", "-").stdout
    fr = np.frombuffer(raw, np.uint8).reshape(-1, size, size).astype(np.float32)
    d = np.abs(np.diff(fr, axis=0)).mean((1, 2))  # mean pixel change per 1/fps s (0-255)
    return d


def onsets(p, sr=8000, hop=0.02):
    x = np.frombuffer(ff("-i", p, "-vn", "-ac", "1", "-ar", str(sr), "-f", "f32le", "-").stdout, np.float32)
    if not len(x):
        return 0.0
    h = int(sr * hop)
    rms = np.sqrt(np.mean(x[: len(x) // h * h].reshape(-1, h) ** 2, 1)) + 1e-6
    db = 20 * np.log10(rms)
    floor = np.percentile(db, 30) + 6
    rise = db[3:] - db[:-3]  # 60 ms rise
    hits = np.flatnonzero((rise > 9) & (db[3:] > floor))
    hits = hits[np.insert(np.diff(hits) > 5, 0, True)] if len(hits) else hits  # ≥ 0.1 s apart
    return len(hits) / (len(db) * hop)


def palette(p, dur, k=5):
    from PIL import Image
    with tempfile.TemporaryDirectory() as t:
        ff("-i", p, "-vf", f"fps={12 / max(dur, 1):.4f},scale=96:-2,tile=12x1", "-frames:v", "1", f"{t}/m.png")
        im = Image.open(f"{t}/m.png").convert("RGB").quantize(k)
        pal, counts = im.getpalette()[: k * 3], sorted(im.getcolors(), reverse=True)
        return [("#%02x%02x%02x" % tuple(pal[i * 3: i * 3 + 3]), round(c / sum(n for n, _ in counts), 2)) for c, i in counts]


def study(p, out):
    dur, w, h, fps = probe(p)
    c = cuts(p)
    ch = cuts(p, 0.08)  # partial-frame changes too: a cut inside a card, a cutaway, a flash
    shots = np.diff([0.0, *c, dur])
    mo = motion(p)
    m, s = measure(p)
    num = {
        "file": Path(p).name, "seconds": round(dur, 1), "size": f"{w}x{h}", "fps": fps,
        "hard_cuts": len(c), "cuts_per_10s": round(len(c) / dur * 10, 1), "median_shot_s": round(float(np.median(shots)), 2),
        "changes_per_10s": round(len(ch) / dur * 10, 1),
        "motion_median": round(float(np.median(mo)), 2), "hold_share": round(float((mo < 1.0).mean()), 2),
        "fast_move_share": round(float((mo > 12).mean()), 2),
        "loudness_lufs": s["I"], "true_peak_dbtp": s["TP"], "loudness_range_lu": s["LRA"],
        "transients_per_s": round(onsets(p), 2), "palette": palette(p, dur), "cut_times": [round(x, 2) for x in c],
    }
    out.mkdir(parents=True, exist_ok=True)
    cols = min(10, max(1, round(dur)))
    ff("-y", "-i", p, "-vf", f"fps=1,scale=200:-2,tile={cols}x{int(np.ceil(dur / cols))}", "-frames:v", "1", str(out / "sheet.jpg"))
    ff("-y", "-t", "3", "-i", p, "-vf", "fps=10,scale=160:-2,tile=10x3", "-frames:v", "1", str(out / "strip.jpg"))
    (out / "numbers.json").write_text(json.dumps(num, indent=1), encoding="utf-8")
    (out / "notes.md").write_text(NOTES.format(**{**num, "palette": ", ".join(f"{a} {b:.0%}" for a, b in num["palette"])}), encoding="utf-8")
    return num


NOTES = """# Reference: {file}
Measured: {seconds} s · {size} @ {fps} fps · {hard_cuts} hard cuts ({cuts_per_10s}/10 s, median shot {median_shot_s} s; {changes_per_10s} visual changes/10 s) ·
motion median {motion_median} (holds {hold_share:.0%}, fast moves {fast_move_share:.0%}) · {loudness_lufs} LUFS, TP {true_peak_dbtp} dBTP ·
{transients_per_s} hits/s · palette {palette}

Fill after looking at sheet.jpg and strip.jpg (write what you SEE, with timestamps):
- Structure / beats:
- Layout + safe zones (where the subject, text and graphics sit):
- Type (family class, weight, size vs frame, how words enter/leave):
- Camera + motion devices (zooms, whips, morphs; their length in frames):
- Transitions:
- Graphics vocabulary (cards, chips, icons, UI, maps…):
- Sound (music style, which visual events get SFX):
- What makes it work (generalisable):
- Do NOT copy (their footage, music, logos, signature layouts, exact wording):
"""

PROFILE = """# STYLE_PROFILE: {name}
Reference-based settings for this user/channel (not model training). Built from {n} studied references in `{src}`.
Edit freely; the skill reads this file before planning. Private: keep it and the references out of public repos.

## Measured (medians across references)
| Thing | Value | Use as |
|---|---|---|
| Length | {seconds} s | default target length |
| Shot length | {median_shot_s} s median, {cuts_per_10s} hard cuts / 10 s | cut rhythm |
| Visual changes | {changes_per_10s} / 10 s (cuts, cutaways, punches, partial-frame) | how often something new happens |
| Motion | median {motion_median}, holds {hold_share:.0%}, fast moves {fast_move_share:.0%} | how busy the frame is |
| Loudness | {loudness_lufs} LUFS, true peak {true_peak_dbtp} dBTP | master target (mix_check --target) |
| Hits | {transients_per_s} transients / s | SFX density ceiling |
| Colours | {palette} | palette family (not exact brand colours) |

## Art direction (write from the notes.md files)
- Look / palette / materials:
- Typography:
- Camera + composition:
- Motion + transitions:
- B-roll / footage use:
- Captions:
- Music + SFX:
- Always:
- Never:
"""


def merge(src: Path, out: Path):
    rows = [json.loads(f.read_text(encoding="utf-8")) for f in sorted(src.glob("*/numbers.json"))]
    assert rows, f"no */numbers.json under {src}: run ref_study.py on references first"
    med = {k: round(statistics.median(r[k] for r in rows), 2) for k in ("seconds", "median_shot_s", "cuts_per_10s", "changes_per_10s", "motion_median", "hold_share",
                                                                      "fast_move_share", "loudness_lufs", "true_peak_dbtp", "transients_per_s")}
    pal = sorted({c for r in rows for c, s in r["palette"][:2]})
    out.write_text(PROFILE.format(name=out.parent.resolve().name, n=len(rows), src=src.as_posix(), palette=" ".join(pal), **med), encoding="utf-8")
    return med


def selfcheck():
    with tempfile.TemporaryDirectory() as t:
        v = f"{t}/v.mp4"
        # 4 s: 2 s red, hard cut, 2 s moving blue square; a 1 kHz beep at 1 s and 3 s
        ff("-f", "lavfi", "-i", "color=red:s=320x180:d=2,format=yuv420p", "-f", "lavfi", "-i",
           "color=blue:s=320x180:d=2[b];color=white:s=40x40:d=2[w];[b][w]overlay=x='t*120':y=60,format=yuv420p",
           "-f", "lavfi", "-i", "sine=f=1000:d=4,volume='if(lt(mod(t,2),1),0,1)':eval=frame",
           "-filter_complex", "[0][1]concat=n=2:v=1[v]", "-map", "[v]", "-map", "2", "-shortest", "-r", "30", v)
        n = study(v, Path(t) / "s" / "v")
        assert n["hard_cuts"] == 1 and abs(n["cut_times"][0] - 2) < 0.1, n
        assert n["hold_share"] > 0.3 and 0.2 < n["transients_per_s"] < 1.5, n
        assert (Path(t) / "s/v/sheet.jpg").exists() and "Do NOT copy" in (Path(t) / "s/v/notes.md").read_text(encoding="utf-8")
        assert merge(Path(t) / "s", Path(t) / "P.md")["seconds"] == n["seconds"]
    print("selfcheck ok")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    if "--selfcheck" in sys.argv:
        selfcheck(); sys.exit()
    ap = argparse.ArgumentParser(); ap.add_argument("video", nargs="?"); ap.add_argument("-o", default="study"); ap.add_argument("--merge")
    a = ap.parse_args()
    if a.merge:
        print(json.dumps(merge(Path(a.merge), Path(a.o)), indent=1), f"\n→ {a.o}")
    else:
        n = study(a.video, Path(a.o) / Path(a.video).stem)
        print(json.dumps({k: v for k, v in n.items() if k != "cut_times"}, indent=1), f"\n→ {Path(a.o) / Path(a.video).stem}/ (look at sheet.jpg + strip.jpg, fill notes.md)")
