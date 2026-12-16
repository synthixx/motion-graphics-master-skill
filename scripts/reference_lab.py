#!/usr/bin/env python3
"""Dense reference-video motion study using timestamped frame and optical-flow signals.

This is an analysis aid, not an artistic judge. Global flow is a camera-motion
candidate; residual flow is local-motion evidence. Parallax, cuts, occlusion,
rolling shutter and moving backgrounds can confound that separation, so notes
and frame inspection remain mandatory.

Usage:
  python reference_lab.py ref.mp4 -o study/ref-name --sample-fps 10
  python reference_lab.py ref.mp4 -o study/ref-name --sample-fps source --max-frames 20000
  python reference_lab.py --selfcheck

Requires ffmpeg + ffprobe and numpy. OpenCV is optional; install
opencv-python-headless to enable dense optical-flow estimates.
"""
from __future__ import annotations

import argparse
import csv
import json
import math
import re
import statistics
import subprocess
import sys
from pathlib import Path
from typing import Any

try:
    import numpy as np
except ImportError as exc:
    raise SystemExit("reference_lab.py requires numpy; install with: pip install numpy") from exc

try:
    import cv2  # type: ignore
except ImportError:
    cv2 = None


def run(command: list[str], *, check: bool = True) -> subprocess.CompletedProcess[bytes]:
    try:
        return subprocess.run(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=check)
    except FileNotFoundError as exc:
        raise RuntimeError(f"required executable not found: {command[0]} (install ffmpeg and ffprobe)") from exc
    except subprocess.CalledProcessError as exc:
        detail = exc.stderr.decode("utf-8", "replace")[-1200:]
        raise RuntimeError(f"command failed ({command[0]}): {detail}") from exc


def parse_rate(value: str) -> float:
    if "/" in value:
        n, d = value.split("/", 1)
        return float(n) / float(d) if float(d) else 0.0
    return float(value)


def probe(path: Path) -> dict[str, Any]:
    result = run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(path)])
    data = json.loads(result.stdout.decode("utf-8"))
    video = next((s for s in data.get("streams", []) if s.get("codec_type") == "video"), None)
    if not video:
        raise ValueError(f"no video stream found: {path}")
    audio = any(s.get("codec_type") == "audio" for s in data.get("streams", []))
    fps = parse_rate(video.get("avg_frame_rate", "0/0")) or parse_rate(video.get("r_frame_rate", "0/0"))
    duration = float(data.get("format", {}).get("duration") or video.get("duration") or 0)
    if duration <= 0 or fps <= 0:
        raise ValueError("video duration/FPS could not be determined")
    return {
        "file": path.name, "duration_seconds": duration, "width": int(video["width"]),
        "height": int(video["height"]), "fps": fps, "has_audio": audio,
        "video_codec": video.get("codec_name"), "audio_stream_present": audio,
    }


def scene_candidates(path: Path, threshold: float = 0.20) -> list[float]:
    result = run([
        "ffmpeg", "-hide_banner", "-i", str(path), "-vf",
        f"select='gt(scene,{threshold})',showinfo", "-an", "-f", "null", "-"], check=False)
    log = result.stderr.decode("utf-8", "replace")
    return [float(x) for x in re.findall(r"pts_time:([0-9.]+)", log)]


def flow_summary(flow: np.ndarray) -> dict[str, float | str]:
    """Summarise a dense flow field; estimates are deliberately not semantic labels."""
    if flow.ndim != 3 or flow.shape[2] != 2:
        raise ValueError("flow must have shape (height, width, 2)")
    gx = float(np.median(flow[..., 0]))
    gy = float(np.median(flow[..., 1]))
    magnitude = np.sqrt(flow[..., 0] ** 2 + flow[..., 1] ** 2)
    residual = np.sqrt((flow[..., 0] - gx) ** 2 + (flow[..., 1] - gy) ** 2)
    global_mag = math.hypot(gx, gy)
    local_mag = float(np.median(residual))
    total = float(np.median(magnitude))
    if total < 0.15:
        label = "low_motion_or_hold"
    elif global_mag > local_mag * 1.35:
        label = "global_flow_dominant"
    elif local_mag > global_mag * 1.35:
        label = "local_flow_dominant"
    else:
        label = "mixed_flow"
    return {
        "global_dx_px_per_sample": gx, "global_dy_px_per_sample": gy,
        "global_flow_magnitude": global_mag, "local_flow_median": local_mag,
        "total_flow_median": total, "flow_signal": label,
    }


def frame_metrics(previous: np.ndarray, current: np.ndarray) -> dict[str, float]:
    if previous.shape != current.shape:
        raise ValueError("sampled frames must have identical dimensions")
    delta = np.abs(current.astype(np.float32) - previous.astype(np.float32))
    h, w = delta.shape
    regions = []
    for row in range(3):
        for col in range(3):
            y0, y1 = row * h // 3, (row + 1) * h // 3
            x0, x1 = col * w // 3, (col + 1) * w // 3
            regions.append(float(delta[y0:y1, x0:x1].mean()))
    return {
        "pixel_change_mean": float(delta.mean()),
        "pixel_change_p95": float(np.percentile(delta, 95)),
        "active_regions_3x3": float(sum(x >= 1.0 for x in regions)),
        "region_change_spread": float(np.std(regions)),
    }


def _read_exact(pipe: Any, size: int) -> bytes:
    chunks = bytearray()
    while len(chunks) < size:
        part = pipe.stdout.read(size - len(chunks))
        if not part:
            break
        chunks.extend(part)
    return bytes(chunks)


def analyse(path: Path, output: Path, sample_fps: str = "10", width: int = 320,
            max_frames: int = 0, cut_threshold: float = 0.20, flow_every: int = 3,
            use_flow: bool = True) -> dict[str, Any]:
    meta = probe(path)
    fps = meta["fps"] if sample_fps == "source" else float(sample_fps)
    if fps <= 0 or fps > meta["fps"] * 1.05:
        raise ValueError(f"sample FPS must be >0 and no more than source FPS ({meta['fps']:.3f})")
    if width < 64 or width > 1920:
        raise ValueError("analysis width must be between 64 and 1920")
    if flow_every < 1:
        raise ValueError("flow_every must be at least 1")
    height = max(2, int(round(meta["height"] * width / meta["width"] / 2) * 2))
    frame_bytes = width * height
    command = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-i", str(path), "-vf",
               f"fps={fps:.8f},scale={width}:{height},format=gray", "-an", "-f", "rawvideo", "-pix_fmt", "gray", "-"]
    proc = subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    rows: list[dict[str, Any]] = []
    previous = None
    previous_time = 0.0
    flow_previous = None
    flow_previous_time = 0.0
    flow_available = cv2 is not None and use_flow
    if flow_available:
        cv2.setNumThreads(1)
    index = 0
    try:
        while True:
            if max_frames and index >= max_frames:
                break
            raw = _read_exact(proc, frame_bytes)
            if len(raw) != frame_bytes:
                break
            gray = np.frombuffer(raw, dtype=np.uint8).reshape((height, width)).copy()
            time_s = index / fps
            row: dict[str, Any] = {
                "sample_index": index, "time_seconds": round(time_s, 6),
                "frame_time_ms": round(time_s * 1000, 3),
            }
            if previous is not None:
                row.update({"delta_interval_ms": round((time_s - previous_time) * 1000, 3), **frame_metrics(previous, gray)})
            if flow_available and index % flow_every == 0:
                if flow_previous is not None:
                    flow = cv2.calcOpticalFlowFarneback(flow_previous, gray, None, 0.5, 3, 15, 3, 5, 1.2, 0)
                    row["flow_delta_interval_ms"] = round((time_s - flow_previous_time) * 1000, 3)
                    row.update(flow_summary(flow))
                    # Nine region vectors are spatial evidence, not persistent object IDs.
                    for r in range(3):
                        for c in range(3):
                            y0, y1 = r * height // 3, (r + 1) * height // 3
                            x0, x1 = c * width // 3, (c + 1) * width // 3
                            region = flow[y0:y1, x0:x1]
                            row[f"r{r+1}c{c+1}_dx"] = round(float(np.median(region[..., 0])), 4)
                            row[f"r{r+1}c{c+1}_dy"] = round(float(np.median(region[..., 1])), 4)
                flow_previous, flow_previous_time = gray.copy(), time_s
            rows.append(row)
            previous, previous_time = gray, time_s
            index += 1
    finally:
        # A capped dense sample intentionally stops before EOF; terminate ffmpeg
        # before reading stderr so it cannot block writing the unread remainder.
        capped = bool(max_frames and index >= max_frames)
        if capped and proc.poll() is None:
            proc.kill()
            return_code = proc.wait()
            stderr = proc.stderr.read() if proc.stderr else b""
        else:
            stderr = proc.stderr.read() if proc.stderr else b""
            return_code = proc.wait()
        if proc.stdout:
            proc.stdout.close()
        if return_code != 0 and not capped:
            raise RuntimeError("ffmpeg frame decode failed: " + stderr.decode("utf-8", "replace")[-1000:])

    if len(rows) < 2:
        raise RuntimeError("fewer than two frames decoded; check the video and ffmpeg decoder")
    deltas = [float(r.get("pixel_change_mean", 0)) for r in rows[1:]]
    flow_rows = [r for r in rows if "flow_signal" in r]
    counts: dict[str, int] = {}
    for row in flow_rows:
        label = str(row["flow_signal"])
        counts[label] = counts.get(label, 0) + 1
    cuts = scene_candidates(path, cut_threshold)
    summary = {
        **meta, "analysis_sample_fps": fps, "analysis_dimensions": f"{width}x{height}",
        "sampled_frames": len(rows), "sampled_intervals": max(0, len(rows) - 1),
        "pixel_change_median": round(float(statistics.median(deltas)), 4),
        "pixel_change_p95": round(float(np.percentile(deltas, 95)), 4),
        "hold_signal_share": round(sum(x < 1.0 for x in deltas) / len(deltas), 4),
        "scene_change_candidates_seconds": [round(x, 3) for x in cuts],
        "optical_flow_available": flow_available,
        "optical_flow_sample_every": flow_every if flow_available else None,
        "optical_flow_measurements": len(flow_rows),
        "flow_signal_counts": counts,
        "flow_interpretation_warning": "Global/local flow are heuristic signals, not reliable camera/object identity. Verify by inspecting frames and motion strips.",
        "privacy_note": "Reference media is analysed locally; do not commit other creators' footage or generated frame extracts.",
    }

    output.mkdir(parents=True, exist_ok=True)
    csv_path = output / "motion_samples.csv"
    columns = sorted({k for row in rows for k in row})
    with csv_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=columns)
        writer.writeheader()
        writer.writerows(rows)
    (output / "profile.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    cut_lines = "\n".join(
        f"- {t:.3f}s — scene-change candidate; inspect whether this is an edit or an internal visual change" for t in cuts
    ) or "- No candidate cuts detected."
    flow_lines = "\n".join(f"- {k}: {v}" for k, v in sorted(counts.items())) or "- Optical flow unavailable (install opencv-python-headless for flow estimates)."
    notes = f"""# Reference motion study — {path.name}

## Source facts
- Duration: {meta['duration_seconds']:.3f}s
- Source: {meta['width']}×{meta['height']} @ {meta['fps']:.3f} FPS
- Audio stream: {'present' if meta['has_audio'] else 'not present'}
- Sampled: {len(rows)} frames at {fps:.3f} FPS ({width}×{height})

## Measured signals
- Median mean pixel change per sample: {summary['pixel_change_median']}
- 95th-percentile mean pixel change: {summary['pixel_change_p95']}
- Low-change interval share (<1.0): {summary['hold_signal_share']:.1%}
- Optical flow available: {flow_available}
- Flow signal counts:
{flow_lines}

## Scene-change candidates
{cut_lines}

## Required human / vision review
For each important passage, record the source time and frame range. Distinguish what actually moves:
- Camera: pan / tilt / push / pull / orbit / roll / locked / uncertain.
- Hero object: translation / rotation / scale / deformation / reveal / state change.
- Secondary objects: independent motion, lag, reaction, collision or overlap.
- Typography: layout, tracking, line-break, reveal, exit and reading hold.
- Design: silhouette, geometry, materials, surface detail, light direction, shadow and reflection.
- Continuity: what enters, exits, transforms or carries into the next shot.
- Sound: speech, music, ambience, foley, UI feedback, transient and silence.
- Generalisable principle versus creator-specific signature.
- Do not reproduce footage, music, logos, exact layout, copy or protected signature work.

## Confidence warning
Optical-flow labels are evidence only. Global flow can be caused by a moving background; object flow can be caused by parallax, deformation or cuts. Confirm with frames and, where practical, a human/vision review.
"""
    (output / "notes.md").write_text(notes, encoding="utf-8")
    return summary


def selfcheck() -> None:
    field = np.zeros((24, 24, 2), dtype=np.float32)
    field[..., 0] = 2.0
    field[..., 1] = -1.0
    result = flow_summary(field)
    assert result["flow_signal"] == "global_flow_dominant", result
    assert abs(float(result["global_flow_magnitude"]) - math.sqrt(5)) < 1e-5
    a = np.zeros((9, 9), dtype=np.uint8)
    b = a.copy()
    b[:, 3:6] = 100
    metrics = frame_metrics(a, b)
    assert metrics["pixel_change_mean"] > 0 and metrics["active_regions_3x3"] >= 3, metrics
    print("PASS reference_lab selfcheck")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("video", nargs="?")
    ap.add_argument("-o", "--out", default="reference-study")
    ap.add_argument("--sample-fps", default="10", help="sampling rate or 'source' for every source frame")
    ap.add_argument("--width", type=int, default=320)
    ap.add_argument("--max-frames", type=int, default=0, help="0 means process the entire video")
    ap.add_argument("--cut-threshold", type=float, default=0.20)
    ap.add_argument("--flow-every", type=int, default=3, help="run optical flow every N decoded samples (pixel metrics still run on every sample)")
    ap.add_argument("--no-flow", action="store_true", help="disable optional OpenCV flow estimates")
    ap.add_argument("--selfcheck", action="store_true")
    args = ap.parse_args()
    if args.selfcheck:
        selfcheck()
        return
    if not args.video:
        ap.error("video path is required")
    result = analyse(Path(args.video), Path(args.out), args.sample_fps, args.width, args.max_frames,
                     args.cut_threshold, args.flow_every, not args.no_flow)
    print(json.dumps(result, indent=2))
    print(f"\nWROTE: {args.out}/profile.json, motion_samples.csv, notes.md")


if __name__ == "__main__":
    main()
