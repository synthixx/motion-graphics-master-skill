#!/usr/bin/env python3
"""Measured draft QA for Motion Graphics Master v2.

Requires ffmpeg/ffprobe. Optional numpy enables pixel-difference beat checks.
The tool reports measured facts; it does not claim to judge taste or critic scores.
"""
import argparse, hashlib, json, shutil, subprocess, sys, tempfile
from pathlib import Path

def sha256_file(path):
    h=hashlib.sha256()
    with open(path,"rb") as f:
        for chunk in iter(lambda:f.read(1024*1024),b""): h.update(chunk)
    return h.hexdigest()

def probe(path):
    raw=subprocess.check_output(["ffprobe","-v","error","-show_streams","-show_format","-of","json",str(path)],text=True)
    return json.loads(raw)

def selfcheck():
    sample={"streams":[{"codec_type":"video","width":1920,"height":1080}]}
    assert any(s.get("codec_type")=="video" for s in sample["streams"])
    assert not any(s.get("codec_type")=="audio" for s in sample["streams"])
    with tempfile.TemporaryDirectory() as folder:
        sample_file=Path(folder)/"render.mp4"; sample_file.write_bytes(b"render receipt")
        assert len(sha256_file(sample_file)) == 64
    print("PASS qa_check.py selfcheck (stream classification + render hash)")

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("video",nargs="?"); p.add_argument("--beats"); p.add_argument("--fps",type=int,default=30)
    p.add_argument("--max-pace-gap",type=float,default=3.5); p.add_argument("--json",default="qa-report.json"); p.add_argument("--selfcheck",action="store_true")
    a=p.parse_args()
    if a.selfcheck: selfcheck(); return
    if not a.video: p.error("video is required")
    video=Path(a.video)
    if not video.is_file(): sys.exit(f"Missing video: {video}")
    if not shutil.which("ffprobe"): sys.exit("ffprobe is required")
    meta=probe(video); streams=meta.get("streams",[])
    v=next((s for s in streams if s.get("codec_type")=="video"),None)
    if not v: sys.exit("FAIL: no video stream")
    duration=float(meta["format"].get("duration",0)); fps=a.fps
    try:
        num,den=v.get("r_frame_rate","30/1").split("/"); fps=float(num)/float(den)
    except Exception: pass
    report={"video":str(video),"render_sha256":sha256_file(video),"duration_seconds":duration,"fps":fps,"width":v.get("width"),"height":v.get("height"),
            "has_audio":any(s.get("codec_type")=="audio" for s in streams),"checks":[]}
    def add(name,ok,detail): report["checks"].append({"check":name,"status":"PASS" if ok else "REVIEW","detail":detail})
    add("render_exists",video.stat().st_size>1024,f"{video.stat().st_size} bytes")
    add("duration",duration>0,f"{duration:.2f}s")
    add("audio_stream",report["has_audio"],"audio stream present" if report["has_audio"] else "no audio stream detected")
    if a.beats:
        beats=json.loads(Path(a.beats).read_text(encoding="utf-8")).get("beats",[])
        # Sample paired frames at key-word frame and three frames later; pixel difference is a proxy,
        # not semantic proof that the correct object appeared.
        try:
            import numpy as np
            checked=[]
            for b in beats:
                f=max(0,int(b["frame"])); cmd=["ffmpeg","-v","error","-i",str(video),"-vf",f"select='eq(n,{f})+eq(n,{f+3})'","-vsync","0","-frames:v","2","-f","rawvideo","-pix_fmt","gray","-"]
                raw=subprocess.check_output(cmd); frame_bytes=int(v["width"])*int(v["height"])
                if len(raw)>=frame_bytes*2:
                    x=np.frombuffer(raw[:frame_bytes],dtype=np.uint8).astype(np.int16)
                    y=np.frombuffer(raw[frame_bytes:frame_bytes*2],dtype=np.uint8).astype(np.int16)
                    checked.append(float(np.mean(np.abs(x-y)))>1.0)
                else: checked.append(False)
            passed=sum(checked)
            add("beat_pixel_change",passed==len(checked),f"{passed}/{len(checked)} key-beat samples changed within 3 frames; pixel change is not semantic verification")
        except ImportError: add("beat_pixel_change",False,"numpy unavailable; install numpy to enable pixel sampling")
        except Exception as e: add("beat_pixel_change",False,f"sampling unavailable: {e}")
    report["pass_count"]=sum(x["status"]=="PASS" for x in report["checks"])
    report["review_count"]=sum(x["status"]!="PASS" for x in report["checks"])
    Path(a.json).write_text(json.dumps(report,indent=2),encoding="utf-8")
    for c in report["checks"]: print(f"{c['status']}: {c['check']} — {c['detail']}")
    print(f"Report: {a.json}")
if __name__=="__main__": main()
