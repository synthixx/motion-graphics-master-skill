#!/usr/bin/env python3
"""Frame-sampled reference motion profiler. Requires ffmpeg/ffprobe, numpy, Pillow; OpenCV is optional."""
import argparse,csv,json,shutil,subprocess,sys
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw

def run(cmd): return subprocess.run(cmd,check=True,capture_output=True)
def probe(path):
 d=json.loads(run(["ffprobe","-v","error","-select_streams","v:0","-show_entries","stream=width,height,r_frame_rate:format=duration","-of","json",str(path)]).stdout);s=d["streams"][0];n,q=s["r_frame_rate"].split("/")
 return float(d["format"]["duration"]),int(s["width"]),int(s["height"]),int(n)/int(q)
def decode(path,fps,width):
 _,sw,sh,_=probe(path);h=max(2,int(round((sh*width/sw)/2)*2))
 raw=run(["ffmpeg","-v","error","-i",str(path),"-an","-vf",f"fps={fps},scale={width}:{h}:flags=area,format=gray","-f","rawvideo","-pix_fmt","gray","-"]).stdout
 size=width*h;usable=len(raw)//size*size
 if not usable:raise RuntimeError("ffmpeg decoded no frames")
 return np.frombuffer(raw[:usable],np.uint8).reshape(-1,h,width)
def analyse(frames,fps):
 try: import cv2
 except ImportError: cv2=None
 rows=[];prev=None
 for i,frame in enumerate(frames):
  delta=0.;cx=cy=residual=None
  if prev is not None:
   delta=float(np.abs(frame.astype(np.int16)-prev.astype(np.int16)).mean())
   if cv2 is not None:
    flow=cv2.calcOpticalFlowFarneback(prev,frame,None,.5,3,15,3,5,1.2,0);fx,fy=flow[...,0],flow[...,1];cx=float(np.median(fx));cy=float(np.median(fy));residual=float(np.sqrt((fx-cx)**2+(fy-cy)**2).mean())
  rows.append({"index":i,"time_seconds":round(i/fps,4),"mean_pixel_delta":round(delta,4),"estimated_camera_dx_px":None if cx is None else round(cx,4),"estimated_camera_dy_px":None if cy is None else round(cy,4),"residual_local_motion_px":None if residual is None else round(residual,4)})
  prev=frame
 return rows,cv2 is not None
def events(rows,fps):
 v=np.array([r["mean_pixel_delta"] for r in rows],float)
 if len(v)<3:return []
 base=float(np.median(v[1:]));mad=float(np.median(np.abs(v[1:]-base)))+1e-6;threshold=max(base*1.8,base+3*mad,1.5);peaks=[i for i in range(1,len(v)) if v[i]>=threshold];chosen=[];gap=max(1,round(.18*fps))
 for i in peaks:
  if chosen and i-chosen[-1]<gap:
   if v[i]>v[chosen[-1]]:chosen[-1]=i
  else:chosen.append(i)
 return [{"time_seconds":rows[i]["time_seconds"],"sample_index":i,"mean_pixel_delta":rows[i]["mean_pixel_delta"]} for i in chosen]
def make_sheet(frames,rows,out,fps):
 picks=set(range(0,len(frames),max(1,round(fps))));picks.update(int(e["sample_index"]) for e in events(rows,fps));tiles=[]
 for i in sorted(picks):
  im=Image.fromarray(frames[i]).convert("RGB");w=240;h=max(1,round(im.height*w/im.width));im=im.resize((w,h));tile=Image.new("RGB",(w,h+26),"white");tile.paste(im,(0,0));ImageDraw.Draw(tile).text((7,h+5),f"{rows[i]['time_seconds']:.3f}s delta {rows[i]['mean_pixel_delta']:.1f}",fill="black");tiles.append(tile)
 if not tiles:return
 ch=max(x.height for x in tiles);cols=6;sheet=Image.new("RGB",(cols*w,((len(tiles)+cols-1)//cols)*ch),"#e8e8e8")
 for i,t in enumerate(tiles):sheet.paste(t,((i%cols)*w,(i//cols)*ch))
 sheet.save(out,quality=88)
def study(path,out,sample_fps=10,width=320):
 dur,sw,sh,sfps=probe(path);fps=min(float(sample_fps),sfps);frames=decode(path,fps,width);rows,flow=analyse(frames,fps);ev=events(rows,fps);out.mkdir(parents=True,exist_ok=True)
 with (out/"frame_motion.csv").open("w",newline="",encoding="utf-8") as f:w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
 ds=[r["mean_pixel_delta"] for r in rows[1:]] or [0]
 result={"source":str(path),"duration_seconds":dur,"source_resolution":[sw,sh],"source_fps":round(sfps,4),"analysis_sample_fps":round(fps,4),"sample_count":len(rows),"opencv_flow_available":flow,"motion_delta_median":round(float(np.median(ds)),4),"motion_delta_p95":round(float(np.percentile(ds,95)),4),"events":ev,"limitations":["Pixel delta is not semantic motion.","Median optical flow estimates dominant/global motion, not guaranteed camera tracking.","Residual flow indicates local motion but does not identify object identities."]}
 (out/"motion_profile.json").write_text(json.dumps(result,indent=2),encoding="utf-8");make_sheet(frames,rows,out/"motion_contact_sheet.jpg",fps)
 (out/"README.md").write_text(f"# Motion profile\n\nSource: {path.name}\nDuration: {dur:.3f}s\nResolution: {sw}x{sh} @ {sfps:.3f} FPS\nAnalysed: {len(rows)} samples @ {fps:.3f} FPS\nOptical flow: {'available' if flow else 'not installed; pixel-delta fallback'}\n\nFiles: frame_motion.csv, motion_profile.json, motion_contact_sheet.jpg. Pixel change is not semantic understanding.\n",encoding="utf-8")
 return result
def selfcheck():
 z=np.zeros((48,80),np.uint8);a=z.copy();a[10:20,10:20]=255;b=z.copy();b[10:20,16:26]=255;r,_=analyse(np.stack([a,b,b]),10);assert r[1]["mean_pixel_delta"]>0 and r[2]["mean_pixel_delta"]==0;print("PASS motion_profile selfcheck")
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument("video",nargs="?");p.add_argument("-o","--out",default="motion-study");p.add_argument("--sample-fps",type=float,default=10);p.add_argument("--width",type=int,default=320);p.add_argument("--selfcheck",action="store_true");a=p.parse_args()
 if a.selfcheck:selfcheck();return
 if not a.video:p.error("video is required")
 if not shutil.which("ffmpeg") or not shutil.which("ffprobe"):p.error("ffmpeg and ffprobe are required")
 if a.sample_fps<=0 or a.width<64:p.error("sample-fps must be positive and width >= 64")
 r=study(Path(a.video),Path(a.out),a.sample_fps,a.width);print(json.dumps({k:v for k,v in r.items() if k!="events"}|{"event_count":len(r["events"])},indent=2))
if __name__=="__main__":main()
