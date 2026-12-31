#!/usr/bin/env python3
"""Measure music candidates for fair A/B audition without changing source files.

Uses FFmpeg loudnorm analysis to report integrated loudness and true peak, then calculates
a safe suggested gain toward a shared target. It does not process, replace, or select audio.
"""
import argparse
import json
import re
import subprocess
import sys
from pathlib import Path


def parse_loudnorm(stderr):
    blocks = re.findall(r"\{[^{}]*\}", stderr, flags=re.S)
    for block in reversed(blocks):
        try:
            data = json.loads(block)
            if "input_i" in data and "input_tp" in data:
                return data
        except json.JSONDecodeError:
            continue
    raise ValueError("FFmpeg did not return loudnorm measurements")


def recommendation(measurement, target_i=-18.0, ceiling_tp=-1.5):
    loudness = float(measurement["input_i"])
    true_peak = float(measurement["input_tp"])
    if loudness <= -99:
        raise ValueError("audio is silent or integrated loudness is unavailable")
    gain = target_i - loudness
    peak_limited = ceiling_tp - true_peak
    safe_gain = min(gain, peak_limited)
    return {"input_i_lufs": loudness, "input_tp_dbtp": true_peak,
            "target_i_lufs": target_i, "ceiling_tp_dbtp": ceiling_tp,
            "suggested_gain_db": round(safe_gain, 2),
            "target_loudness_reached": safe_gain == gain}


def measure(path):
    cmd = ["ffmpeg", "-hide_banner", "-nostats", "-i", str(path),
           "-af", "loudnorm=I=-18:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"]
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode:
        raise RuntimeError(result.stderr[-1200:])
    return parse_loudnorm(result.stderr)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("audio", nargs="+")
    p.add_argument("-o", "--output", default="music-ab-report.json")
    p.add_argument("--target", type=float, default=-18.0)
    p.add_argument("--true-peak", type=float, default=-1.5)
    a = p.parse_args()
    rows = []
    try:
        for name in a.audio:
            m = measure(name)
            rows.append({"file": name, **recommendation(m, a.target, a.true_peak)})
    except (OSError, RuntimeError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr); return 2
    report = {"schema_version": 1, "note": "Measurement only; audition candidates at matched loudness. No source was modified.", "candidates": rows}
    Path(a.output).write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(f"Measured {len(rows)} candidates -> {a.output}")
    for r in rows:
        status = "target reachable" if r["target_loudness_reached"] else "true-peak limited"
        print(f"{r['file']}: {r['input_i_lufs']:.1f} LUFS, {r['input_tp_dbtp']:.1f} dBTP; gain {r['suggested_gain_db']:+.2f} dB ({status})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
