#!/usr/bin/env python3
"""Route one Motion Graphics Master input without asking unnecessary questions.

Examples:
  python scripts/route.py --topic "Why every business needs an AI agent"
  python scripts/route.py --script script.txt --format auto
  python scripts/route.py --voice vo.wav --script script.txt
  python scripts/route.py --footage raw.mp4
Outputs a stable JSON contract for downstream stages. No files are modified.
"""
import argparse, json, re
from pathlib import Path

VIDEO = {".mp4", ".mov", ".mkv", ".webm", ".avi", ".m4v"}
AUDIO = {".wav", ".mp3", ".m4a", ".aac", ".flac", ".ogg", ".opus"}

def infer_format(hint: str, text: str) -> str:
    if hint and hint != "auto": return hint
    s = text.lower()
    if re.search(r"\b(reel|short|tiktok|vertical|9:16)\b", s): return "9:16"
    if re.search(r"\b(youtube|website|portfolio|landscape|16:9)\b", s): return "16:9"
    return "16:9"

def route(topic=None, script=None, voice=None, footage=None, format_hint="auto", output=""):
    supplied = [("topic", topic), ("script", script), ("voice", voice), ("footage", footage)]
    for kind, value in supplied:
        if value and kind != "topic" and not Path(value).is_file():
            raise ValueError(f"{kind} input does not exist: {value}")
    if voice:
        mode = "voice"
        if Path(voice).suffix.lower() not in AUDIO: raise ValueError("voice input must be an audio file")
    elif footage:
        mode = "footage"
        if Path(footage).suffix.lower() not in VIDEO: raise ValueError("footage input must be a video file")
    elif script:
        mode = "script"
    elif topic:
        mode = "topic"
    else:
        raise ValueError("Provide exactly one primary input: --topic, --script, --voice or --footage")
    text = topic or (Path(script).read_text(encoding="utf-8") if script else "")
    if script and voice:
        text = Path(script).read_text(encoding="utf-8")
    words = len(re.findall(r"\b[\w’'-]+\b", text))
    seconds = round(words / 150 * 60) if words else (40 if mode == "topic" else None)
    result = {
        "schema_version": 1, "mode": mode, "topic": topic or None,
        "script_path": script or None, "voice_path": voice or None,
        "footage_path": footage or None, "timing_source": "user_voice" if voice else ("footage_transcript" if footage else "generated_voice"),
        "script_is_authoritative": bool(script and not voice),
        "voice_wins_timing": bool(voice), "format": infer_format(format_hint, topic or text),
        "estimated_duration_seconds": seconds, "word_count": words,
        "default_voice": "am_liam", "language": "infer_from_input",
        "output_dir": output or "motion-graphics-output"
    }
    return result

def main():
    p=argparse.ArgumentParser(description=__doc__)
    g=p.add_mutually_exclusive_group(required=True)
    g.add_argument("--topic"); g.add_argument("--script"); g.add_argument("--voice"); g.add_argument("--footage")
    p.add_argument("--with-script", help="Optional spelling reference when --voice is supplied")
    p.add_argument("--format", choices=["auto","9:16","16:9","1:1"], default="auto")
    p.add_argument("--output", default="")
    a=p.parse_args()
    result=route(topic=a.topic, script=a.script or a.with_script, voice=a.voice, footage=a.footage, format_hint=a.format, output=a.output)
    print(json.dumps(result, ensure_ascii=False, indent=2))
if __name__=="__main__": main()
