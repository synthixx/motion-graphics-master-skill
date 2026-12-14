#!/usr/bin/env python3
"""Word-align an existing voice file with faster-whisper; never alters the source audio."""
import argparse, difflib, json, re, sys
from pathlib import Path

def norm(s): return re.sub(r"[^\w]+","",s.lower(),flags=re.UNICODE)
def snap_to_energy(start, samples, rate, radius=.12):
    """Snap a timestamp to the nearest local RMS-energy onset; returns original if unavailable."""
    if samples is None or rate<=0:return start
    import numpy as np
    lo=max(1,int((start-radius)*rate)); hi=min(len(samples)-1,int((start+radius)*rate))
    if hi<=lo:return start
    win=max(1,int(.012*rate)); best=start; best_score=-1
    for i in range(lo,hi,win):
        a=max(0,i-win); b=min(len(samples),i+win)
        score=float(np.sqrt(np.mean(np.square(samples[a:b])))) if b>a else 0
        if score>best_score:best_score=score;best=i/rate
    return best

def align_words(transcribed, script_words=None):
    """Keep transcript timings; use supplied script spelling for matched words only."""
    out=[dict(w) for w in transcribed]
    if not script_words:return out
    left=[norm(w.get("text","")) for w in out]; right=[norm(x) for x in script_words]
    matcher=difflib.SequenceMatcher(a=left,b=right,autojunk=False)
    for tag,i1,i2,j1,j2 in matcher.get_opcodes():
        if tag=="equal":
            for i,j in zip(range(i1,i2),range(j1,j2)):out[i]["text"]=script_words[j]
        elif tag=="replace" and (i2-i1)==(j2-j1):
            for i,j in zip(range(i1,i2),range(j1,j2)):out[i]["text"]=script_words[j]
    return out

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("audio");p.add_argument("--script");p.add_argument("-o","--output",default="words.json")
    p.add_argument("--model",default="base");p.add_argument("--language",default="en");p.add_argument("--selfcheck",action="store_true");a=p.parse_args()
    if a.selfcheck:
        assert norm("Synthixx,")=="synthixx"
        x=align_words([{"text":"synthixx,","start":0.1,"end":0.4}],["Synthixx"])
        assert x[0]["text"]=="Synthixx"
        print("PASS align.py selfcheck");return
    try:
        from faster_whisper import WhisperModel
    except ImportError:sys.exit("Install faster-whisper to align audio: pip install faster-whisper")
    audio=Path(a.audio)
    if not audio.is_file():sys.exit(f"Audio not found: {audio}")
    script_lines=Path(a.script).read_text(encoding="utf-8").splitlines() if a.script else []
    script_words=[w for line in script_lines for w in re.findall(r"[\w’'-]+",line,flags=re.UNICODE)]
    model=WhisperModel(a.model,device="cpu",compute_type="int8")
    segments,_=model.transcribe(str(audio),language=a.language,word_timestamps=True,vad_filter=False)
    words=[]; segment_lines=[]
    for seg in segments:
        segment_words=[]
        for w in (seg.words or []):
            item={"text":w.word.strip(),"start":round(float(w.start),4),"end":round(float(w.end),4)}
            words.append(item); segment_words.append(item)
        if segment_words:segment_lines.append({"text":seg.text.strip(),"start":segment_words[0]["start"],"end":segment_words[-1]["end"]})
    if not words:sys.exit("No word timestamps returned; source audio was not modified.")
    try:
        import soundfile as sf
        samples,rate=sf.read(str(audio),dtype="float32")
        if getattr(samples,"ndim",1)>1:samples=samples.mean(axis=1)
        for w in words:w["start"]=round(snap_to_energy(w["start"],samples,rate),4)
    except ImportError:
        print("NOTE: soundfile unavailable; kept Whisper word starts without energy snapping.")
    words=align_words(words,script_words)
    lines=[]
    if script_lines:
        cursor=0
        for line in script_lines:
            count=len(re.findall(r"[\w’'-]+",line,flags=re.UNICODE)); group=words[cursor:cursor+count]
            if group:lines.append({"text":line,"start":group[0]["start"],"end":group[-1]["end"]})
            cursor+=count
    else:
        lines=segment_lines
    Path(a.output).write_text(json.dumps({"words":words,"lines":lines},ensure_ascii=False,indent=2),encoding="utf-8")
    print(f"Aligned {len(words)} words -> {a.output}; original audio unchanged")
if __name__=="__main__":main()
