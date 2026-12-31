#!/usr/bin/env python3
"""Evidence-only visual activity diagnostics for an encoded video.

Samples small grayscale frames with FFmpeg and reports low-change passages and high-change
bursts. It does not fail a film or decide whether a quiet shot is artistically wrong.
Requires ffmpeg on PATH.
"""
import argparse
import json
import subprocess
import sys
from pathlib import Path


def frame_activity(previous, current, width, height):
    if len(previous) != width * height or len(current) != width * height:
        raise ValueError("frame byte count does not match dimensions")
    diffs = [abs(a - b) for a, b in zip(previous, current)]
    total = max(1, width * height)
    edge = [diffs[y * width + x] for y in range(height) for x in range(width)
            if x < width * 0.2 or x >= width * 0.8 or y < height * 0.2 or y >= height * 0.8]
    core = [diffs[y * width + x] for y in range(height) for x in range(width)
            if width * 0.2 <= x < width * 0.8 and height * 0.2 <= y < height * 0.8]
    mean = lambda xs: sum(xs) / max(1, len(xs)) / 255.0
    return {"mean": mean(diffs), "core": mean(core), "edge": mean(edge)}


def ranges(samples, fps, threshold, min_seconds, mode):
    hits = [s for s in samples if s[mode] <= threshold] if mode != "burst" else [s for s in samples if s["mean"] >= threshold]
    groups = []
    for s in hits:
        if not groups or s["frame"] - groups[-1][-1]["frame"] > 1:
            groups.append([s])
        else:
            groups[-1].append(s)
    out = []
    for group in groups:
        duration = len(group) / fps
        if duration >= min_seconds:
            out.append({"from_frame": group[0]["frame"], "to_frame": group[-1]["frame"],
                        "from_seconds": round(group[0]["frame"] / fps, 3),
                        "to_seconds": round(group[-1]["frame"] / fps, 3),
                        "duration_seconds": round(duration, 3),
                        "peak_or_floor": round((max if mode == "burst" else min)(x[mode if mode != "burst" else "mean"] for x in group), 5)})
    return out


def analyse_bytes(raw, width, height, fps, threshold=0.012, quiet_seconds=1.5):
    size = width * height
    if size <= 0 or len(raw) < size * 2 or len(raw) % size:
        raise ValueError("not enough complete grayscale frames")
    frames = [raw[i:i + size] for i in range(0, len(raw), size)]
    samples = []
    for i in range(1, len(frames)):
        samples.append({"frame": i, **frame_activity(frames[i - 1], frames[i], width, height)})
    return {"schema_version": 1, "sample_fps": fps, "sampled_frames": len(frames),
            "quiet_passages": ranges(samples, fps, threshold, quiet_seconds, "mean"),
            "high_change_bursts": ranges(samples, fps, max(threshold * 5, 0.08), 0.25, "burst"),
            "samples": samples}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("video")
    p.add_argument("-o", "--output", default="activity-report.json")
    p.add_argument("--fps", type=float, default=5.0)
    p.add_argument("--width", type=int, default=64)
    p.add_argument("--height", type=int, default=36)
    p.add_argument("--threshold", type=float, default=0.012)
    p.add_argument("--quiet-seconds", type=float, default=1.5)
    a = p.parse_args()
    vf = f"fps={a.fps},scale={a.width}:{a.height},format=gray"
    cmd = ["ffmpeg", "-v", "error", "-i", a.video, "-vf", vf, "-f", "rawvideo", "-pix_fmt", "gray", "-"]
    try:
        proc = subprocess.run(cmd, capture_output=True, check=True)
        report = analyse_bytes(proc.stdout, a.width, a.height, a.fps, a.threshold, a.quiet_seconds)
    except (OSError, subprocess.CalledProcessError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr); return 2
    Path(a.output).write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(f"{report['sampled_frames']} sampled frames -> {a.output}")
    for q in report["quiet_passages"]:
        print(f"QUIET {q['from_seconds']:.2f}s–{q['to_seconds']:.2f}s ({q['duration_seconds']:.2f}s) — inspect, not an automatic defect")
    for b in report["high_change_bursts"]:
        print(f"BURST {b['from_seconds']:.2f}s–{b['to_seconds']:.2f}s ({b['duration_seconds']:.2f}s) — inspect for intentionality")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
