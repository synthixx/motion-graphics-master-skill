#!/usr/bin/env python3
"""Route one Motion Graphics Master input without asking unnecessary questions."""
import argparse, json, re, sys, tempfile
from pathlib import Path
VIDEO={".mp4",".mov",".mkv",".webm",".avi",".m4v"}; AUDIO={".wav",".mp3",".m4a",".aac",".flac",".ogg",".opus"}
def infer_format(hint,text):
    if hint and hint!="auto": return hint
    s=text.lower()
    if re.search(r"\b(reel|short|tiktok|vertical|9:16)\b",s): return "9:16"
    if re.search(r"\b(youtube|website|portfolio|landscape|16:9)\b",s): return "16:9"
    return "16:9"
def route(topic=None,script=None,voice=None,footage=None,format_hint="auto",output=""):
    supplied=[("topic",topic),("script",script),("voice",voice),("footage",footage)]
    for kind,value in supplied:
        if value and kind!="topic" and not Path(value).is_file(): raise ValueError(f"{kind} input does not exist: {value}")
    if sum(bool(v) for _,v in supplied)!=1 and not (voice and script and not topic and not footage):
        raise ValueError("Provide one primary input; --script may accompany --voice as spelling guidance")
    if voice:
        mode="voice"
        if Path(voice).suffix.lower() not in AUDIO: raise ValueError("voice input must be an audio file")
    elif footage:
        mode="footage"
        if Path(footage).suffix.lower() not in VIDEO: raise ValueError("footage input must be a video file")
    elif script: mode="script"
    elif topic: mode="topic"
    else: raise ValueError("Provide --topic, --script, --voice or --footage")
    text=topic or (Path(script).read_text(encoding="utf-8") if script else "")
    count=len(re.findall(r"\b[\w’'-]+\b",text))
    return {"schema_version":1,"mode":mode,"topic":topic or None,"script_path":script or None,"voice_path":voice or None,
      "footage_path":footage or None,"timing_source":"user_voice" if voice else ("footage_transcript" if footage else "generated_voice"),
      "script_is_authoritative":bool(script and not voice),"voice_wins_timing":bool(voice),
      "format":infer_format(format_hint,topic or text),"estimated_duration_seconds":round(count/150*60) if count else (40 if mode=="topic" else None),
      "word_count":count,"default_voice":"am_liam","language":"infer_from_input","output_dir":output or "motion-graphics-output"}
def selfcheck():
    with tempfile.TemporaryDirectory() as d:
        s=Path(d)/"s.txt"; s.write_text("Hello world")
        assert route(script=str(s))["mode"]=="script"
        assert route(topic="Make a Reel")["format"]=="9:16"
        assert route(topic="A topic")["estimated_duration_seconds"]==40
        v=Path(d)/"v.wav"; v.write_bytes(b"RIFF")\n        assert route(script=str(s),voice=str(v))["mode"]=="voice"
    print("PASS route.py selfcheck")
def main():
    p=argparse.ArgumentParser(description=__doc__); g=p.add_mutually_exclusive_group()
    g.add_argument("--topic"); g.add_argument("--script"); g.add_argument("--voice"); g.add_argument("--footage")
    p.add_argument("--with-script"); p.add_argument("--format",choices=["auto","9:16","16:9","1:1"],default="auto")
    p.add_argument("--output",default=""); p.add_argument("--selfcheck",action="store_true"); a=p.parse_args()
    if a.selfcheck: selfcheck(); return
    if not any((a.topic,a.script,a.voice,a.footage)): p.error("provide one primary input")
    print(json.dumps(route(a.topic,a.script or a.with_script,a.voice,a.footage,a.format,a.output),ensure_ascii=False,indent=2))
if __name__=="__main__": main()
