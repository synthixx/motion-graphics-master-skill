#!/usr/bin/env python3
"""Generate English narration with local Kokoro, then align it to words.json.

Requires kokoro, soundfile, numpy, ffmpeg and faster-whisper. Model weights are
managed by Kokoro's installed package/cache; this script does not mirror weights.
"""
import argparse, re, subprocess, sys, tempfile
from pathlib import Path

def pauses(lines):
    return [.5 if re.match(r"(?i)^but\b",line.strip()) else .25 for line in lines[1:]]
def output_paths(output):
    out=Path(output)
    out.parent.mkdir(parents=True,exist_ok=True)
    return out,out.with_suffix(".raw.wav")

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("script");p.add_argument("--voice",default="am_liam")
    p.add_argument("--speed",type=float,default=1.03);p.add_argument("--output",default="vo.wav")
    p.add_argument("--words",default="words.json");p.add_argument("--model",default="base");p.add_argument("--selfcheck",action="store_true");a=p.parse_args()
    if a.selfcheck:
        assert pauses(["Hello.","But this changed."])==[.5]
        assert pauses(["Hello.","Next line."])==[.25]
        with tempfile.TemporaryDirectory() as folder:
            out,raw=output_paths(Path(folder)/"nested"/"voice.wav")
            assert out.parent.is_dir() and raw.name=="voice.raw.wav"
        print("PASS voice.py selfcheck");return
    if not 0.8<=a.speed<=1.2:sys.exit("--speed must be between 0.8 and 1.2")
    try:
        import numpy as np
        import soundfile as sf
        from kokoro import KPipeline
    except ImportError:sys.exit("Install kokoro, numpy and soundfile. This script does not download model files itself.")
    script=Path(a.script)
    if not script.is_file():sys.exit(f"Script not found: {script}")
    lines=[x.strip() for x in script.read_text(encoding="utf-8").splitlines() if x.strip()]
    if not lines:sys.exit("Script is empty")
    # Kokoro's English pipeline is used for the requested am_liam default.
    if not a.voice.startswith("am_"):sys.exit("This initial voice.py supports Kokoro American English voices (am_*). Other languages need a matching language/voice pipeline.")
    pipeline=KPipeline(lang_code="a")
    chunks=[]; rate=24000
    for i,line in enumerate(lines):
        generated=list(pipeline(line,voice=a.voice,speed=a.speed))
        if not generated:sys.exit(f"Kokoro returned no audio for line {i+1}")
        audio=np.concatenate([np.asarray(item[2],dtype=np.float32) for item in generated])
        chunks.append(audio)
        if i<len(lines)-1:
            gap=.5 if re.match(r"(?i)^but\b",lines[i+1]) else .25
            chunks.append(np.zeros(int(rate*gap),dtype=np.float32))
    merged=np.concatenate(chunks)
    out,raw=output_paths(a.output)
    words=Path(a.words);words.parent.mkdir(parents=True,exist_ok=True)
    try:
        sf.write(str(raw),merged,rate)
        subprocess.run(["ffmpeg","-y","-i",str(raw),"-af","loudnorm=I=-16:TP=-1.5:LRA=11","-ar",str(rate),str(out)],check=True,capture_output=True)
    finally:
        raw.unlink(missing_ok=True)
    aligner=Path(__file__).with_name("align.py")
    subprocess.run([sys.executable,str(aligner),str(out),"--script",str(script),"-o",str(words),"--model",a.model],check=True)
    checker=Path(__file__).with_name("voice_check.py")
    subprocess.run([sys.executable,str(checker),str(out)],check=True)
    print(f"Voice ready: {out}; alignment: {a.words}")
if __name__=="__main__":main()
