#!/usr/bin/env python3
"""Validate compiled SFX events, local files and commercial-use provenance.

usage:
  python scripts/sound_check.py motion-timeline.json --project .
  python scripts/sound_check.py --selfcheck

The event src is relative to Remotion public/ (for example sfx/soft-hit.wav).
The media.json manifest stores the corresponding path as public/sfx/soft-hit.wav.
"""
import argparse
import json
import re
import sys
import tempfile
from pathlib import Path

AUDIO_EXT = {".wav", ".mp3", ".ogg", ".m4a", ".flac"}
SAFE = re.compile(r"^[A-Za-z0-9_./-]+$")


def validate_event(event, scene, project, manifest):
    errors = []
    frame = event.get("frame")
    if not isinstance(frame, int) or not scene["start_frame"] <= frame < scene["end_frame"]:
        errors.append(f"{scene['id']}: event frame must be inside the scene")
    if not str(event.get("kind", "")).strip() or not str(event.get("intent", "")).strip():
        errors.append(f"{scene['id']}: every SFX needs a kind and a physical/UI/emotional intent")

    src = event.get("src")
    if not isinstance(src, str) or len(src) > 240 or src.startswith("/") or ".." in src or not SAFE.fullmatch(src):
        errors.append(f"{scene['id']}: unsafe or missing local audio src")
        return errors
    rel = Path(src)
    if rel.suffix.lower() not in AUDIO_EXT:
        errors.append(f"{scene['id']}: unsupported audio extension for {src}")
    file_path = project / "public" / rel
    if not file_path.is_file():
        errors.append(f"{scene['id']}: missing public/{src}")
    manifest_path = f"public/{rel.as_posix()}"
    entry = manifest.get(manifest_path)
    if not entry:
        errors.append(f"{scene['id']}: {manifest_path} has no media.json provenance entry")
    elif not (entry.get("known") and entry.get("commercial") and entry.get("modify")):
        errors.append(f"{scene['id']}: {manifest_path} licence is unknown or does not allow commercial use and modification")

    volume = event.get("volume", 0.25)
    if not isinstance(volume, (int, float)) or not 0 <= volume <= 1:
        errors.append(f"{scene['id']}: volume must be between 0 and 1")
    duration = event.get("duration_frames", 24)
    trim = event.get("trim_start_frames", 0)
    fade_in = event.get("fade_in_frames", 0)
    fade_out = event.get("fade_out_frames", 0)
    vals = (duration, trim, fade_in, fade_out)
    if any(not isinstance(v, int) for v in vals) or duration < 1 or trim < 0 or fade_in < 0 or fade_out < 0 or fade_in + fade_out > duration:
        errors.append(f"{scene['id']}: invalid duration/trim/fade frame values")
    if event.get("bus", "sfx") != "sfx":
        errors.append(f"{scene['id']}: sound_events supports only the sfx bus; keep voice/music separate")
    return errors


def check(plan, project):
    data = json.loads(Path(plan).read_text(encoding="utf-8"))
    manifest_rows = json.loads((project / "media.json").read_text(encoding="utf-8")) if (project / "media.json").is_file() else []
    manifest = {row.get("file"): row for row in manifest_rows}
    errors, count = [], 0
    for scene in data.get("scenes", []):
        occupied = set()
        for event in scene.get("sound_events", []):
            count += 1
            errors.extend(validate_event(event, scene, project, manifest))
            frame = event.get("frame")
            if isinstance(frame, int):
                if frame in occupied:
                    errors.append(f"{scene.get('id')}: two SFX share frame {frame}; stagger them by 1–3 frames")
                occupied.add(frame)
    return errors, count


def selfcheck():
    with tempfile.TemporaryDirectory() as folder:
        root = Path(folder)
        (root / "public/sfx").mkdir(parents=True)
        (root / "public/sfx/hit.wav").write_bytes(b"test")
        (root / "media.json").write_text(json.dumps([{
            "file": "public/sfx/hit.wav", "license": "cc0",
            "known": True, "commercial": True, "modify": True,
        }]), encoding="utf-8")
        plan = root / "motion-timeline.json"
        plan.write_text(json.dumps({"scenes": [{
            "id": "S1", "start_frame": 0, "end_frame": 60,
            "sound_events": [{
                "frame": 20, "kind": "impact", "intent": "hero contacts the floor",
                "src": "sfx/hit.wav", "volume": 0.2,
                "duration_frames": 18, "fade_in_frames": 2, "fade_out_frames": 4,
            }],
        }]}), encoding="utf-8")
        errors, count = check(plan, root)
        assert errors == [] and count == 1, errors
        bad = json.loads(plan.read_text(encoding="utf-8"))
        bad["scenes"][0]["sound_events"].append({
            "frame": 20, "kind": "click", "intent": "second effect",
            "src": "../private.wav", "volume": 1.2,
        })
        plan.write_text(json.dumps(bad), encoding="utf-8")
        errors, _ = check(plan, root)
        joined = " | ".join(errors)
        assert "two SFX share frame 20" in joined and "unsafe or missing local audio src" in joined, joined
    print("PASS sound_check.py selfcheck")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", nargs="?")
    parser.add_argument("--project", default=".")
    parser.add_argument("--selfcheck", action="store_true")
    args = parser.parse_args()
    if args.selfcheck:
        selfcheck()
        return
    if not args.plan:
        parser.error("plan is required unless --selfcheck is used")
    errors, count = check(args.plan, Path(args.project))
    print(f"Checked {count} SFX event(s)")
    if errors:
        print("FAIL\n- " + "\n- ".join(errors))
        sys.exit(1)
    print("PASS")


if __name__ == "__main__":
    main()
