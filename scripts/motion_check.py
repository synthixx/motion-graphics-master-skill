"""motion_check.py: does the rendered preview MOVE like premium motion graphics? Numbers, not taste.

usage: python motion_check.py preview.mp4 [--expect SECONDS] [--shots 0,3.9,7.7,...] [--end-hold 1.4] [--json out.json]
       python motion_check.py --selfcheck
Gates (FAIL is fixed, never argued; V4, after the motionmaxxing render gates):
  G0 render   decodes, not blank (>= 5 % of frames have picture), moves, length = --expect (+-0.15 s) when given
  G2 flat     no run of MORE than 3 frames that are one flat field (a dip <= 3 f inside a transition is fine)
  G3 end      the picture-unchanged end hold <= --end-hold (1.4 s); under 0.6 s = NOTE (ends mid-motion, fine if meant);
              in a cut-led film the last shot (last cut -> end) > 25 % of the film = WARN
Measures (on a 160 px grey proxy, every frame):
  dead air    longest stretch where nothing on screen changes (> 2.0 s = FAIL)
  motion      median frame change; < 0.2 = under-animated (FAIL). 6 premium reference reels: 0.26-3.5
  no rest     share of frames below ambient drift; < 8 % = everything moves all the time, nothing lands (a note)
  focal fill  per sampled frame: share of the frame covered by the content box (detail above the soft background).
              median < 0.15 = objects may be too small (WARN; references 0.09-0.84); the weakest frames are listed
  pace        hard cuts and visual changes per 10 s (report only; compare with your style profile)
  energy      motion per second as a sparkline, to compare with the plan's arc (report only)
Needs numpy + ffmpeg.
"""
import argparse, json, subprocess, sys
import numpy as np

W = 160


def frames(path):
    p = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height,r_frame_rate",
                        "-of", "json", path], capture_output=True, text=True, check=True)
    s = json.loads(p.stdout)["streams"][0]
    num, den = map(int, s["r_frame_rate"].split("/"))
    h = int(round(s["height"] * W / s["width"] / 2) * 2)
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-vf", f"scale={W}:{h}", "-f", "rawvideo", "-pix_fmt", "gray", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, h, W).astype(np.float32), num / den


def box_blur(a, k=15):
    c = np.cumsum(np.cumsum(np.pad(a, k, mode="edge"), 0), 1)
    return (c[2 * k:, 2 * k:] - c[:-2 * k, 2 * k:] - c[2 * k:, :-2 * k] + c[:-2 * k, :-2 * k]) / (2 * k) ** 2


def fill(fr):
    """share of the frame inside the content box (pixels clearly off the soft background)"""
    bg = box_blur(fr)[: fr.shape[0], : fr.shape[1]]
    m = np.abs(fr - bg) > 14
    if m.sum() < 30:
        return 0.0
    ys, xs = np.nonzero(m)
    y0, y1 = np.percentile(ys, [3, 97]); x0, x1 = np.percentile(xs, [3, 97])
    return float((y1 - y0) * (x1 - x0) / (fr.shape[0] * fr.shape[1]))


def empty_poster(fr):
    """frame 0 is the thumbnail feeds show: nearly no pixels off the median grey and almost no edges = blank/black/lone mark
    (thresholds measured by huashu-motion, MIT: subject-first films 7-94 % such pixels and 2-18 % edges, empty < 2.5 % / 1.2 %)"""
    far = float((np.abs(fr - np.median(fr)) > 16).mean())
    edges = float((np.abs(np.diff(fr, axis=1)) > 20).mean())
    return far < 0.03 and edges < 0.012


def analyse(F, fps, end_hold=1.4, shots=None, expect=None):
    d = np.abs(np.diff(F, axis=0)).mean(axis=(1, 2)) if len(F) > 1 else np.zeros(1)
    still = d < 0.08
    runs, cur, start = [], 0, 0
    for i, s in enumerate(list(still) + [False]):
        if s:
            if cur == 0: start = i
            cur += 1
        elif cur:
            runs.append((start / fps, cur / fps)); cur = 0
    dur = len(F) / fps
    # the last run may be an end-card hold up to end_hold s
    worst = [(t, l) for t, l in runs if not (t + l >= dur - 0.2 and l <= end_hold)]
    dead = max([l for _, l in worst], default=0.0)
    hold = float((d < 0.6).mean())  # rest = below ambient drift (calibrated on 6 reference reels)
    med = float(np.median(d))
    cuts = int((d > 28).sum())
    changes = int(((d[1:] > 6) & (d[:-1] <= 6)).sum())
    idx = [int(t * fps) for t in shots] if shots else list(range(0, len(F), max(1, int(fps))))
    fills = [(i / fps, fill(F[min(i, len(F) - 1)])) for i in idx]
    fmed = float(np.median([x for _, x in fills])) if fills else 0.0
    sec = [float(d[int(s * fps):int((s + 1) * fps)].mean()) for s in range(int(dur))] if len(d) else []
    issues, notes = [], []
    # G0 render exists
    content = F.std(axis=(1, 2)) > 2.0
    if content.mean() < 0.05: issues.append(f"G0 blank render: only {content.mean():.0%} of frames have any picture")
    if (d > 0.08).mean() < 0.05: issues.append("G0 the picture does not move")
    if expect and abs(dur - expect) > 0.15 + 1 / fps: issues.append(f"G0 length {dur:.2f} s, plan says {expect:.2f} s")
    # G2 no flat run > 3 frames
    flat = (F.std(axis=(1, 2)) < 1.5) & ((F.max(axis=(1, 2)) - F.min(axis=(1, 2))) < 8)
    run, best, at = 0, 0, 0
    for i, x in enumerate(flat):
        run = run + 1 if x else 0
        if run > best: best, at = run, i - run + 1
    if best > 3: issues.append(f"G2 {best} flat frames at {at / fps:.2f} s: an empty field; keep the world on screen (a dip <= 3 f is fine)")
    # G3 end hold and final shot
    tail = 0
    for x in d[::-1]:
        if x >= 0.35: break
        tail += 1
    tail_s = tail / fps
    if tail_s > end_hold: issues.append(f"G3 end card held {tail_s:.1f} s > {end_hold} s: end once, shorter, or keep it alive")
    elif tail_s < 0.6: notes.append(f"G3 end hold {tail_s:.2f} s < 0.6 s: the film ends mid-motion (fine if meant)")
    cut_t = []
    for i in np.nonzero(d > 28)[0]:  # frames within 3 of each other are one cut
        if not cut_t or (i + 1) / fps - cut_t[-1] > 3 / fps: cut_t.append(round(float(i + 1) / fps, 2))
    if len(cut_t) >= 2 and dur - cut_t[-1] > 0.25 * dur:
        notes.append(f"G3 last shot {dur - cut_t[-1]:.1f} s is > 25 % of the film: does the ending drag?")
    if dead > 2.0: issues.append(f"dead air {dead:.1f} s at {[round(t, 1) for t, l in worst if l == dead][0]} s: nothing moves; add a slow push, drift or the next beat")
    if hold < 0.08: notes.append(f"only {hold:.0%} of frames rest: does each big move land? A short move and then a rest of 0.3-1 s reads faster than constant movement")
    if med < 0.2: issues.append(f"motion median {med:.2f} < 0.2 (6 reference reels: 0.26-3.5): under-animated, most frames almost still; "
                                "add camera travel, object moves, ambient drift")
    warns = [f"focal fill median {fmed:.2f} < 0.15: objects may be too small; scale the hero to 50-80 % width"] if fmed < 0.15 else []
    if len(F) and empty_poster(F[0]):
        warns.append("frame 0 is nearly empty: it is the thumbnail feeds show; open on the subject already in frame, moving")
    head_still = [l for t, l in runs if t < 5 and l >= 1.5]
    if dur >= 6 and sec and (max(sec[:5]) < 1.5 or head_still):
        warns.append(f"flat opening: strongest second of the first 5 s moves {max(sec[:5]):.2f}"
                     + (f", still {head_still[0]:.1f} s" if head_still else "") + "; open on a big move and land the first beat before 5 s (unless calm was asked)")
    if len(sec) >= 6 and np.mean(sec) > 0 and np.std(sec) / np.mean(sec) < 0.35:
        notes.append(f"energy is very even (contrast {np.std(sec) / np.mean(sec):.2f} < 0.35): give it fast and slow stretches, a burst and a stop")
    return {"duration": round(dur, 2), "end_hold_s": round(tail_s, 2), "flat_run_f": best, "cuts_at": cut_t, "notes": notes, "dead_air_s": round(dead, 2), "hold_share": round(hold, 3), "motion_median": round(med, 2), "focal_fill_median": round(fmed, 3),
            "weakest_frames": sorted(((round(t, 1), round(x, 2)) for t, x in fills), key=lambda p: p[1])[:4],
            "cuts_per_10s": round(cuts / dur * 10, 2), "changes_per_10s": round(changes / dur * 10, 2),
            "energy": [round(e, 2) for e in sec], "issues": issues, "warnings": warns}


def spark(v):
    bars = " .:-=+*#%@"
    m = max(v) or 1
    return "".join(bars[min(9, int(x / m * 9))] for x in v)


def selfcheck():
    fps, h = 30, 90
    yy, xx = np.mgrid[0:h, 0:W]
    def frame(cx, size):
        return np.where((np.abs(xx - cx) < size) & (np.abs(yy - h / 2) < size * 0.6), 230.0, 20.0)
    # 3 s dead (small square), then 3 s moving big square, then 1.5 s end hold
    F = [frame(40, 6)] * 90 + [frame(30 + i, 50) for i in range(90)] + [frame(120, 50)] * 45
    r = analyse(np.array(F), fps)
    assert r["dead_air_s"] >= 2.9, r
    assert any("frame 0" in w for w in r["warnings"]) and any("flat opening" in w for w in r["warnings"]), r["warnings"]
    assert any("dead air" in i for i in r["issues"]), r["issues"]
    F2 = [frame(30 + (i % 60), 55) for i in range(150)]  # always moving, big
    r2 = analyse(np.array(F2), fps)
    assert r2["dead_air_s"] == 0 and any("rest" in i for i in r2["notes"]), r2
    assert r2["focal_fill_median"] > 0.18 and not r2["warnings"], r2["focal_fill_median"]
    F3 = [frame(40, 6) + (i % 2) * 0.1 for i in range(120)]  # tiny, nearly still (ambient flicker only)
    r3 = analyse(np.array(F3), fps)
    assert any("under-animated" in i for i in r3["issues"]) and r3["warnings"], r3
    r4 = analyse(np.zeros((60, h, W), np.float32), fps, expect=5)  # black 2 s render, plan said 5 s
    j = " | ".join(r4["issues"])
    assert "G0 blank" in j and "does not move" in j and "G0 length" in j and "G2 60 flat" in j, j
    F5 = [frame(30 + i, 50) for i in range(90)] + [frame(120, 50)] * 75  # 2.5 s frozen end card
    assert any("G3 end card" in i for i in analyse(np.array(F5), fps)["issues"])
    assert not any(i.startswith("G") for i in analyse(np.array(F5[:120]), fps)["issues"])  # 1 s end hold is fine
    print("selfcheck ok")


if __name__ == "__main__":
    if "--selfcheck" in sys.argv:
        selfcheck(); sys.exit()
    ap = argparse.ArgumentParser()
    ap.add_argument("video")
    ap.add_argument("--shots", help="comma list of seconds to sample for focal fill (default: every second)")
    ap.add_argument("--end-hold", type=float, default=1.4)
    ap.add_argument("--expect", type=float, help="planned length in seconds (G0)")
    ap.add_argument("--json")
    a = ap.parse_args()
    F, fps = frames(a.video)
    r = analyse(F, fps, a.end_hold, [float(x) for x in a.shots.split(",")] if a.shots else None, a.expect)
    print(f"{r['duration']} s · dead air {r['dead_air_s']} s · motion {r['motion_median']} · rest {r['hold_share']:.0%} · focal fill {r['focal_fill_median']} · "
          f"cuts/10s {r['cuts_per_10s']} · changes/10s {r['changes_per_10s']}".replace("·", "|"))
    print("energy " + spark(r["energy"]))
    print("weakest fill (s, fill): " + ", ".join(f"{t}:{x}" for t, x in r["weakest_frames"]))
    if a.json: json.dump(r, open(a.json, "w"), indent=1)
    print(f"end hold {r['end_hold_s']} s | longest flat run {r['flat_run_f']} f | cuts at {r['cuts_at'][:12]}")
    for w in r["warnings"]: print("WARN " + w)
    for n in r["notes"]: print("NOTE " + n)
    print("FAIL\n- " + "\n- ".join(r["issues"]) if r["issues"] else "PASS")
