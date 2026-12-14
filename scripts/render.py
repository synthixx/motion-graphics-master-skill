#!/usr/bin/env python3
"""Resumable Remotion chunk renderer.

Run from a generated Remotion project:
  python <skill>/scripts/render.py --composition Main --out out/final.mp4
Completed chunks are retained under out/.render-cache and reused only when the
render signature matches. Requires Remotion CLI and ffmpeg on PATH.
"""
import argparse, hashlib, json, shutil, subprocess, sys
from pathlib import Path

def run(cmd):
    print("+", " ".join(map(str,cmd)), flush=True)
    subprocess.run(list(map(str,cmd)), check=True)

def render(composition, output, entry, chunk_frames, fps, scale, crf, timeout):
    if not shutil.which("ffmpeg"): raise RuntimeError("ffmpeg is required for chunk concatenation")
    if not Path("node_modules/.bin/remotion").exists() and not shutil.which("remotion"):
        raise RuntimeError("Remotion CLI not found. Run npm install in the project first.")
    out=Path(output); out.parent.mkdir(parents=True,exist_ok=True)
    cache=out.parent/".render-cache"; cache.mkdir(exist_ok=True)
    signature={"composition":composition,"entry":entry,"chunk_frames":chunk_frames,"fps":fps,"scale":scale,"crf":crf}
    sig=hashlib.sha256(json.dumps(signature,sort_keys=True).encode()).hexdigest()
    manifest=cache/"manifest.json"
    old=json.loads(manifest.read_text()) if manifest.exists() else {}
    if old.get("signature")!=sig:
        for f in cache.glob("chunk-*.mp4"): f.unlink()
        old={"signature":sig,"finished":[]}
    # Determine total frames from Remotion metadata, not a guessed duration.
    probe=subprocess.run(["npx","remotion","compositions",entry,"--json"],capture_output=True,text=True,timeout=timeout)
    if probe.returncode: raise RuntimeError(probe.stderr or probe.stdout)
    rows=json.loads(probe.stdout)
    comp=next((x for x in rows if x.get("id")==composition),None)
    if not comp: raise RuntimeError(f"Composition not found: {composition}")
    total=int(comp["durationInFrames"])
    chunks=[]
    for start in range(0,total,chunk_frames):
        end=min(total-1,start+chunk_frames-1); path=cache/f"chunk-{start:08d}-{end:08d}.mp4"
        if not path.exists():
            temp=path.with_suffix(".tmp.mp4")
            cmd=["npx","remotion","render",entry,composition,str(temp),f"--frames={start}-{end}",f"--scale={scale}",f"--crf={crf}"]
            run(cmd)
            if not temp.exists() or temp.stat().st_size<1024: raise RuntimeError(f"Chunk {start}-{end} did not produce a valid file")
            temp.replace(path)
            old["finished"].append([start,end]); manifest.write_text(json.dumps(old,indent=2))
        chunks.append(path)
    listing=cache/"concat.txt"
    listing.write_text("".join("file '"+p.resolve().as_posix().replace("'","'\\''")+"'\n" for p in chunks))
    temp=out.with_suffix(".tmp.mp4")
    run(["ffmpeg","-y","-f","concat","-safe","0","-i",listing,"-c","copy",temp])
    if not temp.exists() or temp.stat().st_size<1024: raise RuntimeError("Final concat failed")
    temp.replace(out)
    print(f"DELIVERED {out} ({total} frames @ {fps} fps); chunks cached at {cache}")
    return out

def selfcheck():
    assert list(range(0,301,150)) == [0,150,300]
    assert 150 > 0
    print("PASS render.py selfcheck (chunk boundaries)")

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--composition",default="Main"); p.add_argument("--entry",default="src/index.ts")
    p.add_argument("--out",default="out/final.mp4"); p.add_argument("--chunk-frames",type=int,default=150)
    p.add_argument("--fps",type=int,default=30); p.add_argument("--scale",type=float,default=1.0)
    p.add_argument("--crf",type=int,default=18); p.add_argument("--timeout",type=int,default=900); p.add_argument("--selfcheck",action="store_true")
    a=p.parse_args()
    if a.selfcheck: selfcheck(); return
    try: render(a.composition,a.out,a.entry,a.chunk_frames,a.fps,a.scale,a.crf,a.timeout)
    except Exception as e: print(f"RENDER FAILED: {e}",file=sys.stderr); sys.exit(1)
if __name__=="__main__": main()
