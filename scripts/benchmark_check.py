#!/usr/bin/env python3
"""Benchmark completed topic, script and voice-led productions without treating missing work as a pass.

Manifest example: docs/FINAL_PRODUCTION_BENCHMARK.md
The suite routes each input, runs release_gate.py, then checks final render metadata and
explicit render-time/memory/chunk-resume measurements. It never generates a missing video.
"""
import argparse
import json
import subprocess
import sys
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent
MODES = ("topic", "script", "voice")
TIMING = {"topic": "generated_voice", "script": "generated_voice", "voice": "user_voice"}


def run_json(command, cwd):
    result = subprocess.run(command, cwd=cwd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if result.returncode:
        raise RuntimeError((result.stdout + result.stderr)[-4000:])
    return json.loads(result.stdout)


def route_mode(mode, input_data, root, output_format="9:16", verify_audio=True):
    command = [sys.executable, str(SCRIPTS / "route.py"), "--format", output_format]
    if mode == "topic":
        topic = str(input_data.get("topic", "")).strip()
        if not topic:
            raise ValueError("topic input needs a non-empty topic")
        command += ["--topic", topic]
    elif mode == "script":
        script = (root / str(input_data.get("script", ""))).resolve()
        if not script.is_file():
            raise FileNotFoundError(f"script input missing: {script}")
        command += ["--script", str(script)]
    elif mode == "voice":
        voice = (root / str(input_data.get("voice", ""))).resolve()
        if not voice.is_file():
            raise FileNotFoundError(f"voice input missing: {voice}")
        if verify_audio:
            probe = subprocess.run(
                ["ffprobe", "-v", "error", "-show_entries", "stream=codec_type", "-of", "json", str(voice)],
                capture_output=True, text=True, encoding="utf-8", errors="replace",
            )
            if probe.returncode:
                raise ValueError(f"voice input is not a readable media file: {voice}")
            streams = json.loads(probe.stdout).get("streams", [])
            if not any(stream.get("codec_type") == "audio" for stream in streams):
                raise ValueError(f"voice input has no audio stream: {voice}")
        command += ["--voice", str(voice)]
        if input_data.get("script"):
            script = (root / str(input_data["script"])).resolve()
            if not script.is_file():
                raise FileNotFoundError(f"voice spelling-guidance script missing: {script}")
            command += ["--with-script", str(script)]
    else:
        raise ValueError(f"unknown benchmark mode: {mode}")
    routed = run_json(command, root)
    if routed.get("mode") != mode:
        raise ValueError(f"route.py classified {mode} input as {routed.get('mode')}")
    if routed.get("timing_source") != TIMING[mode]:
        raise ValueError(f"{mode} timing authority must be {TIMING[mode]}")
    if routed.get("format") != output_format:
        raise ValueError(f"{mode} route did not preserve target format {output_format}")
    return routed


def check_video_metadata(qa, target):
    errors = []
    if qa.get("width") != target["width"] or qa.get("height") != target["height"]:
        errors.append(f"resolution must be {target['width']}x{target['height']}, got {qa.get('width')}x{qa.get('height')}")
    fps = float(qa.get("fps", 0) or 0)
    if abs(fps - target["fps"]) > 0.05:
        errors.append(f"frame rate must be {target['fps']} fps, got {fps:g}")
    duration = float(qa.get("duration_seconds", 0) or 0)
    if not target["min_duration_seconds"] <= duration <= target["max_duration_seconds"]:
        errors.append(f"duration {duration:.2f}s outside {target['min_duration_seconds']}–{target['max_duration_seconds']}s")
    if not qa.get("has_audio"):
        errors.append("final MP4 has no audio stream")
    if not qa.get("render_sha256"):
        errors.append("QA report has no render SHA-256")
    return errors


def check_performance(metrics_path, target, root):
    if not metrics_path:
        return {"status": "NOT_RUN", "reason": "render_metrics JSON not supplied"}
    path = (root / metrics_path).resolve()
    if not path.is_file():
        return {"status": "NOT_RUN", "reason": f"render_metrics file missing: {path}"}
    metrics = json.loads(path.read_text(encoding="utf-8"))
    required = ("wall_seconds", "peak_memory_mb", "chunk_resume_verified")
    missing = [key for key in required if key not in metrics or metrics[key] is None]
    if missing:
        return {"status": "NOT_RUN", "reason": "missing measured fields: " + ", ".join(missing)}
    errors = []
    if float(metrics["wall_seconds"]) <= 0 or float(metrics["wall_seconds"]) > target["max_wall_seconds"]:
        errors.append(f"render wall time outside 0..{target['max_wall_seconds']}s")
    if float(metrics["peak_memory_mb"]) <= 0 or float(metrics["peak_memory_mb"]) > target["max_peak_memory_mb"]:
        errors.append(f"peak memory outside 0..{target['max_peak_memory_mb']} MB")
    if metrics["chunk_resume_verified"] is not True:
        errors.append("chunk resume was not verified")
    return {"status": "FAIL" if errors else "PASS", "errors": errors, "metrics": metrics}


def check_mode(mode, config, root, target):
    result = {"mode": mode, "status": "NOT_RUN", "gates": {}}
    if not config:
        result["reason"] = "mode benchmark configuration was not supplied"
        return result
    project_root = (root / config.get("project_root", ".")).resolve()
    try:
        routed = route_mode(mode, config.get("input", {}), project_root, target["format"])
        result["route"] = {"status": "PASS", "result": routed}
    except (ValueError, FileNotFoundError, RuntimeError, KeyError) as exc:
        result["route"] = {"status": "FAIL", "reason": str(exc)}
        result["status"] = "FAIL"
        return result

    release = config.get("release", {})
    required = ("video", "project", "beats", "script", "words", "sound_plan", "critic")
    missing = [key for key in required if not release.get(key)]
    if missing:
        result["gates"]["release"] = {"status": "NOT_RUN", "reason": "missing release inputs: " + ", ".join(missing)}
        result["status"] = "NOT_RUN"
        return result

    output_name = release.get("report", "release-gate.json")
    qa_name = release.get("qa_report", "qa-report.json")
    command = [
        sys.executable, str(SCRIPTS / "release_gate.py"),
        "--project-root", str(project_root),
        "--video", release["video"],
        "--project", release["project"],
        "--beats", release["beats"],
        "--script", release["script"],
        "--words", release["words"],
        "--sound-plan", release["sound_plan"],
        "--critic", release["critic"],
        "--qa-report", qa_name,
        "--output", output_name,
        "--target-lufs", str(target["target_lufs"]),
    ]
    run = subprocess.run(command, cwd=project_root, capture_output=True, text=True, encoding="utf-8", errors="replace")
    gate_path = project_root / output_name
    if not gate_path.is_file():
        result["gates"]["release"] = {"status": "FAIL", "reason": "release_gate.py did not write its report"}
        result["status"] = "FAIL"
        return result
    gate_report = json.loads(gate_path.read_text(encoding="utf-8"))
    result["gates"]["release"] = {
        "status": "PASS" if run.returncode == 0 and gate_report.get("overall") == "RELEASE_READY" else "FAIL",
        "overall": gate_report.get("overall"),
        "gates": gate_report.get("gates", {}),
        "output": (run.stdout + run.stderr)[-4000:],
    }

    qa_path = project_root / qa_name
    if qa_path.is_file():
        qa = json.loads(qa_path.read_text(encoding="utf-8"))
        metadata_errors = check_video_metadata(qa, target)
        result["gates"]["delivery_metadata"] = {"status": "FAIL" if metadata_errors else "PASS", "errors": metadata_errors, "metadata": {
            "width": qa.get("width"), "height": qa.get("height"), "fps": qa.get("fps"),
            "duration_seconds": qa.get("duration_seconds"), "has_audio": qa.get("has_audio"),
            "render_sha256": qa.get("render_sha256"),
        }}
    else:
        result["gates"]["delivery_metadata"] = {"status": "NOT_RUN", "reason": "qa-report.json missing"}

    result["gates"]["performance"] = check_performance(config.get("render_metrics"), target, project_root)
    statuses = [gate.get("status") for gate in result["gates"].values()]
    result["status"] = "PASS" if statuses and all(status == "PASS" for status in statuses) else (
        "FAIL" if "FAIL" in statuses else "NOT_RUN"
    )
    return result


def selfcheck():
    import tempfile
    with tempfile.TemporaryDirectory() as folder:
        root = Path(folder)
        script = root / "script.txt"
        script.write_text("A measured benchmark script.", encoding="utf-8")
        voice = root / "voice.wav"
        voice.write_bytes(b"RIFF" + b"\0" * 128)
        topic = route_mode("topic", {"topic": "A practical AI automation story"}, root)
        scripted = route_mode("script", {"script": "script.txt"}, root)
        voiced = route_mode("voice", {"voice": "voice.wav", "script": "script.txt"}, root, verify_audio=False)
        assert topic["timing_source"] == "generated_voice"
        assert scripted["script_is_authoritative"] is True
        assert voiced["voice_wins_timing"] is True
        meta = {"width": 1080, "height": 1920, "fps": 30, "duration_seconds": 42, "has_audio": True, "render_sha256": "a" * 64}
        target = {"width": 1080, "height": 1920, "fps": 30, "min_duration_seconds": 30, "max_duration_seconds": 60}
        assert check_video_metadata(meta, target) == []
        assert check_video_metadata({**meta, "has_audio": False}, target)
    print("PASS benchmark_check.py selfcheck (topic/script/voice routing + output contract)")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", nargs="?")
    parser.add_argument("--project-root", default=".")
    parser.add_argument("--output", default="benchmark-report.json")
    parser.add_argument("--selfcheck", action="store_true")
    args = parser.parse_args()
    if args.selfcheck:
        selfcheck()
        return
    if not args.manifest:
        parser.error("benchmark manifest is required unless --selfcheck is used")
    root = Path(args.project_root).resolve()
    manifest = json.loads((root / args.manifest).read_text(encoding="utf-8"))
    if manifest.get("schema_version") != 1:
        parser.error("benchmark manifest schema_version must be 1")
    target = {
        "format": manifest.get("target", {}).get("format", "9:16"),
        "width": int(manifest.get("target", {}).get("width", 1080)),
        "height": int(manifest.get("target", {}).get("height", 1920)),
        "fps": float(manifest.get("target", {}).get("fps", 30)),
        "min_duration_seconds": float(manifest.get("target", {}).get("min_duration_seconds", 30)),
        "max_duration_seconds": float(manifest.get("target", {}).get("max_duration_seconds", 60)),
        "target_lufs": float(manifest.get("target", {}).get("target_lufs", -14)),
        "max_wall_seconds": float(manifest.get("target", {}).get("max_wall_seconds", 600)),
        "max_peak_memory_mb": float(manifest.get("target", {}).get("max_peak_memory_mb", 8192)),
    }
    modes = manifest.get("modes", {})
    results = [check_mode(mode, modes.get(mode, {}), root, target) for mode in MODES]
    overall = "PASS" if all(r["status"] == "PASS" for r in results) else (
        "FAIL" if any(r["status"] == "FAIL" for r in results) else "NOT_RUN"
    )
    report = {"schema_version": 1, "target": target, "modes": results, "overall": overall}
    output = Path(args.output)
    if not output.is_absolute():
        output = root / output
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(report, indent=2), encoding="utf-8")
    for result in results:
        print(f"{result['status']}: {result['mode']}")
    print(f"BENCHMARK {overall} — report: {output}")
    if overall != "PASS":
        sys.exit(1)


if __name__ == "__main__":
    main()
