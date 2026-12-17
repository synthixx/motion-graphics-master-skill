#!/usr/bin/env python3
"""Run the production release gates and report PASS, FAIL or NOT_RUN without inventing evidence.

Example:
  python scripts/release_gate.py --video out/final.mp4 --project project.json \
    --beats beats.json --script script.txt --words words.json \
    --sound-plan motion-timeline.json --critic critic-report.json --project-root .
"""
import argparse
import json
import subprocess
import sys
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent


def run(name, command, cwd):
    try:
        result = subprocess.run(command, cwd=cwd, capture_output=True, text=True, encoding="utf-8", errors="replace")
        return {
            "status": "PASS" if result.returncode == 0 else "FAIL",
            "exit_code": result.returncode,
            "output": (result.stdout + result.stderr)[-6000:],
        }
    except OSError as exc:
        return {"status": "FAIL", "exit_code": None, "output": str(exc)}


def not_run(reason):
    return {"status": "NOT_RUN", "output": reason}


def main_check(args):
    root = Path(args.project_root).resolve()
    video = Path(args.video)
    if not video.is_absolute():
        video = root / video
    video = video.resolve()
    report_path = Path(args.qa_report)
    if not report_path.is_absolute():
        report_path = root / report_path
    gates = {}

    if not video.is_file() or video.stat().st_size < 1024:
        gates["technical"] = {"status": "FAIL", "output": f"Missing or invalid render: {video}"}
    else:
        command = [sys.executable, str(SCRIPTS / "qa_check.py"), str(video), "--json", str(report_path)]
        if args.beats:
            command += ["--beats", str((root / args.beats).resolve())]
        result = run("technical", command, root)
        if result["status"] == "PASS" and report_path.is_file():
            qa = json.loads(report_path.read_text(encoding="utf-8"))
            checks = qa.get("checks", [])
            failed = [c for c in checks if c.get("status") != "PASS"]
            if failed:
                result["status"] = "REVIEW"
                result["output"] += "\nQA review items: " + "; ".join(c.get("check", "?") for c in failed)
        gates["technical"] = result

    if args.script and args.words:
        gates["sync"] = run("sync", [
            sys.executable, str(SCRIPTS / "sync_check.py"), "vo",
            str((root / args.script).resolve()), str((root / args.words).resolve()),
        ], root)
    else:
        gates["sync"] = not_run("script and word-alignment JSON are both required")

    if video.is_file():
        command = [sys.executable, str(SCRIPTS / "mix_check.py"), str(video), "--target", str(args.target_lufs)]
        if args.words:
            command += ["--words", str((root / args.words).resolve())]
        gates["audio_mix"] = run("audio_mix", command, root)
    else:
        gates["audio_mix"] = {"status": "FAIL", "output": "render file is missing"}

    if args.project:
        project = str((root / args.project).resolve())
        gates["project_contract"] = run("project_contract", [
            sys.executable, str(SCRIPTS / "studio_check.py"), project,
        ], root)
    else:
        gates["project_contract"] = not_run("studio project JSON was not supplied")

    if args.beats and args.project:
        gates["storyboard"] = run("storyboard", [
            sys.executable, str(SCRIPTS / "storyboard_check.py"),
            str((root / args.beats).resolve()), str((root / args.project).resolve()),
        ], root)
    else:
        gates["storyboard"] = not_run("both beats JSON and studio project JSON are required")

    if args.sound_plan:
        gates["sound_plan"] = run("sound_plan", [
            sys.executable, str(SCRIPTS / "sound_check.py"),
            str((root / args.sound_plan).resolve()), "--project", str(root),
        ], root)
    else:
        gates["sound_plan"] = not_run("compiled sound plan was not supplied")

    if (root / "media.json").is_file():
        gates["media_rights"] = run("media_rights", [
            sys.executable, str(SCRIPTS / "media.py"), "check",
        ], root)
    else:
        gates["media_rights"] = not_run("media.json manifest is missing")

    if args.critic:
        critic_path = (root / args.critic).resolve()
        try:
            critic_report = json.loads(critic_path.read_text(encoding="utf-8"))
            qa_report = json.loads(report_path.read_text(encoding="utf-8"))
            critic_render = Path(str(critic_report.get("render_path", "")))
            if not critic_render.is_absolute():
                critic_render = (root / critic_render).resolve()
            qa_render = Path(str(qa_report.get("video", "")))
            if not qa_render.is_absolute():
                qa_render = (root / qa_render).resolve()
            same_render = (
                critic_render == video and qa_render == video
                and critic_report.get("render_sha256") == qa_report.get("render_sha256")
            )
            if not same_render:
                gates["independent_critic"] = {
                    "status": "FAIL",
                    "output": "critic report does not reference this exact render path and QA SHA-256 receipt",
                }
            else:
                gates["independent_critic"] = run("independent_critic", [
                    sys.executable, str(SCRIPTS / "critic_check.py"), str(critic_path),
                ], root)
        except (OSError, ValueError, KeyError) as exc:
            gates["independent_critic"] = {"status": "FAIL", "output": f"cannot verify critic receipt: {exc}"}
    else:
        gates["independent_critic"] = not_run("blind critic report for this render was not supplied")

    required = tuple(gates)
    ready = all(gates[name]["status"] == "PASS" for name in required)
    report = {
        "schema_version": 1,
        "render_path": str(video),
        "qa_report_path": str(report_path),
        "gates": gates,
        "required_gates": list(required),
        "overall": "RELEASE_READY" if ready else "NOT_RELEASE_READY",
    }
    out = Path(args.output)
    if not out.is_absolute():
        out = root / out
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, indent=2), encoding="utf-8")
    for name, gate in gates.items():
        print(f"{gate['status']}: {name}")
    print(f"{report['overall']} — report: {out}")
    return 0 if ready else 1


def selfcheck():
    gates = {
        "technical": {"status": "PASS"},
        "sync": {"status": "NOT_RUN"},
        "audio_mix": {"status": "PASS"},
    }
    assert not all(g["status"] == "PASS" for g in gates.values())
    gates["sync"]["status"] = "PASS"
    assert all(g["status"] == "PASS" for g in gates.values())
    print("PASS release_gate.py selfcheck")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--video")
    parser.add_argument("--project")
    parser.add_argument("--project-root", default=".")
    parser.add_argument("--beats")
    parser.add_argument("--script")
    parser.add_argument("--words")
    parser.add_argument("--sound-plan")
    parser.add_argument("--critic")
    parser.add_argument("--target-lufs", type=float, default=-14.0)
    parser.add_argument("--qa-report", default="qa-report.json")
    parser.add_argument("--output", default="release-gate.json")
    parser.add_argument("--selfcheck", action="store_true")
    args = parser.parse_args()
    if args.selfcheck:
        selfcheck()
        return
    if not args.video:
        parser.error("--video is required")
    sys.exit(main_check(args))


if __name__ == "__main__":
    main()
