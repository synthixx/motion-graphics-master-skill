"""mix_check.py: measure the audio of a rendered preview (or any video/wav) the way platforms will hear it.

usage: python mix_check.py preview.mp4 [--words public/audio/words.json] [--target -14]      exit 0 = PASS
       python mix_check.py --selfcheck
Needs ffmpeg. Reports integrated loudness (LUFS), true peak, loudness range, and with --words the voice-to-bed gap:
median momentary loudness while someone speaks minus the same in the pauses (music/ambience only).
FAIL: loudness off target by > 2 LU, true peak > -1 dBTP, bed gap < 8 LU (music fights the voice), dead air > 1.5 s.
"""
import argparse, json, re, statistics, subprocess, sys


def measure(path):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", path, "-vn", "-af", "ebur128=peak=true:metadata=0", "-f", "null", "-"],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    m = [(float(t), float(v)) for t, v in re.findall(r"t:\s*([\d.]+)\s+TARGET:.*?M:\s*(-?[\d.]+)", r.stderr)]
    summ = r.stderr[r.stderr.rfind("Summary:"):]
    get = lambda k: float(re.search(rf"{k}:\s*(-?[\d.]+|-inf)", summ).group(1).replace("-inf", "-120"))
    if not m or "Summary:" not in r.stderr:
        sys.exit(f"no audio measured in {path}:\n{r.stderr[-400:]}")
    return m, {"I": get("I"), "LRA": get("LRA"), "TP": get("Peak")}


def verdict(m, s, speech=None, target=-14.0):
    errs, info = [], [f"loudness {s['I']:.1f} LUFS (target {target:g}), true peak {s['TP']:.1f} dBTP, range {s['LRA']:.1f} LU"]
    if abs(s["I"] - target) > 2:
        errs.append(f"loudness {s['I']:.1f} LUFS is {s['I'] - target:+.1f} LU off target: normalise the master (or raise/lower the voice)")
    if s["TP"] > -1.0:
        errs.append(f"true peak {s['TP']:.1f} dBTP > -1: lower the loudest SFX or add a limiter")
    run = 0.0
    for (t0, v), (t1, _) in zip(m, m[1:]):
        run = run + (t1 - t0) if v < -50 else 0.0
        if run > 1.5:
            errs.append(f"dead air around {t1:.1f}s (> 1.5 s of silence)"); break
    if speech:
        inside = lambda t: any(a <= t <= b for a, b in speech)
        sp = [v for t, v in m if inside(t) and v > -70]
        gaps = [v for t, v in m if not any(a - 0.4 <= t <= b + 0.4 for a, b in speech) and v > -70]
        if sp and len(gaps) >= 5:
            g = statistics.median(sp) - statistics.median(gaps)
            info.append(f"voice-to-bed gap {g:.1f} LU (speech {statistics.median(sp):.1f}, pauses {statistics.median(gaps):.1f})")
            if g < 8:
                errs.append(f"bed only {g:.1f} LU under the voice: lower the music/ambience (aim 10-16 LU)")
        else:
            info.append("voice-to-bed gap: not enough pauses to measure")
    return errs, info


def speech_windows(words_json, join=0.35):
    out = []
    for w in json.load(open(words_json, encoding="utf-8"))["words"]:
        if out and w["start"] - out[-1][1] < join:
            out[-1][1] = w["end"]
        else:
            out.append([w["start"], w["end"]])
    return out


def selfcheck():
    m = [(i / 10, -20.0 if (i // 10) % 2 == 0 else -36.0) for i in range(100)]
    e, info = verdict(m, {"I": -14.5, "TP": -1.5, "LRA": 5}, speech=[[0, 0.95], [2, 2.95], [4, 4.95], [6, 6.95], [8, 8.95]])
    assert e == [] and "gap 16.0" in info[1], (e, info)
    e, _ = verdict([(i / 10, -20.0) for i in range(30)] + [(3 + i / 10, -90.0) for i in range(20)], {"I": -9, "TP": 0.2, "LRA": 3},
                   speech=[[0, 1]])
    s = " | ".join(e)
    assert "+5.0 LU off" in s and "true peak 0.2" in s and "dead air" in s, s
    print("selfcheck ok")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    if "--selfcheck" in sys.argv:
        selfcheck(); sys.exit()
    ap = argparse.ArgumentParser(); ap.add_argument("file"); ap.add_argument("--words"); ap.add_argument("--offset", type=float, default=0.0,
                                                                                     help="seconds the voice starts after the video start")
    ap.add_argument("--target", type=float, default=-14.0)
    a = ap.parse_args()
    m, s = measure(a.file)
    sp = [[x + a.offset, y + a.offset] for x, y in speech_windows(a.words)] if a.words else None
    errs, info = verdict(m, s, sp, a.target)
    print("\n".join(info))
    print("PASS" if not errs else "FAIL\n- " + "\n- ".join(errs))
    sys.exit(1 if errs else 0)
