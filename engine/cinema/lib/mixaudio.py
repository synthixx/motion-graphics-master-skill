import json, sys, numpy as np, soundfile as sf, subprocess, os
build, work, DUR = sys.argv[1], sys.argv[2], float(sys.argv[3])
SR = 48000; rng = np.random.default_rng(7)   # fixed seed => deterministic
subprocess.run(["ffmpeg","-y","-loglevel","error","-i",f"{work}/voice.wav","-ar",str(SR),"-ac","1",f"{build}/voice48.wav"],check=True)
v,_ = sf.read(f"{build}/voice48.wav",dtype="float32"); N=int(DUR*SR)
voice=np.zeros(N,np.float32); voice[:min(N,len(v))]=v[:N]; voice/=max(1e-6,np.abs(voice).max()); voice*=0.85
t=lambda d: np.arange(int(d*SR))/SR
def env(x,a,r): n=len(x); e=np.ones(n); na=max(1,int(a*SR)); e[:na]=np.linspace(0,1,na); nr=max(1,int(r*SR)); e[-nr:]*=np.linspace(1,0,nr)**2; return x*e
def noise(n): return rng.standard_normal(n).astype(np.float32)
def filt(x,f1,f2):
    X=np.fft.rfft(x); fr=np.fft.rfftfreq(len(x),1/SR); X[(fr<f1)|(fr>f2)]=0; return np.fft.irfft(X,len(x)).astype(np.float32)
def whoosh(): x=filt(noise(int(0.55*SR)),300,6000); return x*np.sin(np.pi*np.linspace(0,1,len(x)))**2*0.9
def tick(): return env(filt(noise(int(0.03*SR)),2500,9000),0.001,0.028)*0.8
def click(): tt=t(0.06); return (np.sin(2*np.pi*1800*tt)*np.exp(-tt*90)+filt(noise(len(tt)),2000,8000)*np.exp(-tt*120)).astype(np.float32)*0.8
def pop(): d=0.14; tt=t(d); f=700-450*tt/d; return (np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-tt*28)).astype(np.float32)
def soft(): tt=t(0.5); return (np.sin(2*np.pi*140*tt)*np.exp(-tt*7)+0.3*np.sin(2*np.pi*280*tt)*np.exp(-tt*10)).astype(np.float32)*0.9
def hit(): tt=t(0.9); return (np.sin(2*np.pi*(55+40*np.exp(-tt*18))*tt)*np.exp(-tt*5.5)+0.35*filt(noise(len(tt)),80,1200)*np.exp(-tt*14)).astype(np.float32)
def fail(): tt=t(0.45); f=np.where(tt<0.18,330,220); ph=2*np.pi*np.cumsum(f)/SR; return (np.sign(np.sin(ph))*0.25*np.exp(-tt*6)+0.5*np.sin(ph)*np.exp(-tt*6)).astype(np.float32)
def swipe(): x=filt(noise(int(0.3*SR)),2000,10000); return x*np.linspace(0.2,1,len(x))*np.linspace(1,0,len(x))**0.5*0.7
K=dict(whoosh=whoosh,tick=tick,click=click,pop=pop,soft=soft,hit=hit,fail=fail,swipe=swipe)
sfx=np.zeros(N,np.float32)
for c in json.load(open(f"{build}/cues.json")):
    s=K[c["kind"]]()*c["gain"]; i=int(max(0,c["t"])*SR); j=min(N,i+len(s))
    if i<N: sfx[i:j]+=s[:j-i]
k=int(0.12*SR); sm=np.convolve(np.abs(voice),np.ones(k)/k,mode="same"); sfx*=(1-0.55*np.clip(sm/0.08,0,1)).astype(np.float32)   # duck under speech
sfx/=max(1e-6,np.abs(sfx).max()); sfx*=0.09
tt=np.arange(N)/SR; pad=(np.sin(2*np.pi*55*tt)+0.6*np.sin(2*np.pi*82.4*tt+1)+0.4*np.sin(2*np.pi*110*tt+2))*(0.6+0.4*np.sin(2*np.pi*0.11*tt)); pad=(pad/np.abs(pad).max()*0.035).astype(np.float32)
pad*=np.minimum(1,tt/1.5)*np.minimum(1,(DUR-tt)/1.5)
music=np.zeros(N,np.float32)
def synth_music(mood):   # deterministic generative bed: soft plucks over a 4-chord loop + sub pad; moods: bright|calm|tense
    bpm={"bright":108,"calm":84,"tense":96}.get(mood,100); beat=60/bpm; out=np.zeros(N,np.float32)
    roots={"bright":[0,5,7,3],"calm":[0,7,9,5],"tense":[0,3,5,2]}.get(mood,[0,5,7,3]); minor=mood=="tense"
    for bi in range(int(DUR/beat)+1):
        r=roots[(bi//4)%4]; third=3 if minor else 4; notes=[r,r+third,r+7,r+12]; f0=110*2**(r/12)
        n=notes[[0,1,2,3,2,1,2,3][bi%8]]; f=220*2**(n/12); i=int(bi*beat*SR)
        d=int(min(0.5,beat*1.6)*SR); tt2=np.arange(d)/SR; y=(np.sin(2*np.pi*f*tt2)+0.4*np.sin(4*np.pi*f*tt2))*np.exp(-tt2*7)
        if i<N: j=min(N,i+d); out[i:j]+=y[:j-i].astype(np.float32)*0.5
        if bi%4==0 and i<N: d2=int(beat*4*SR); t3=np.arange(d2)/SR; y2=np.sin(2*np.pi*f0/2*t3)*np.minimum(1,t3*4)*np.minimum(1,(beat*4-t3)*2)*0.55; j=min(N,i+d2); out[i:j]+=y2[:j-i].astype(np.float32)
        if bi%2==0 and i<N: d3=int(0.04*SR); h=filt(noise(d3),6000,12000)*np.exp(-np.arange(d3)/SR*90)*0.18; j=min(N,i+d3); out[i:j]+=h[:j-i]
    return out/max(1e-6,np.abs(out).max())
if len(sys.argv)>4 and sys.argv[4].startswith("synth"):
    mu=synth_music(sys.argv[4].split(":")[1] if ":" in sys.argv[4] else "bright"); gain=float(sys.argv[5]) if len(sys.argv)>5 else 0.10
    duck=(1-0.6*np.clip(sm/0.06,0,1)).astype(np.float32); k2=int(0.25*SR); duck=np.convolve(duck,np.ones(k2)/k2,mode="same").astype(np.float32)
    music=(mu*gain*duck*np.minimum(1,tt/1.2)*np.minimum(1,(DUR-tt)/1.8)).astype(np.float32); print("synth music bed mixed")
elif len(sys.argv)>4 and sys.argv[4] and os.path.exists(sys.argv[4]):   # optional music bed: loops to length, ducks under speech, fades in/out
    subprocess.run(["ffmpeg","-y","-loglevel","error","-i",sys.argv[4],"-ar",str(SR),"-ac","1",f"{build}/music48.wav"],check=True)
    mu,_=sf.read(f"{build}/music48.wav",dtype="float32")
    if len(mu)>SR: mu=np.tile(mu,int(np.ceil(N/len(mu))))[:N]; mu/=max(1e-6,np.abs(mu).max())
    gain=float(sys.argv[5]) if len(sys.argv)>5 else 0.10
    duck=(1-0.6*np.clip(sm/0.06,0,1)).astype(np.float32); k2=int(0.25*SR); duck=np.convolve(duck,np.ones(k2)/k2,mode="same").astype(np.float32)
    music=(mu*gain*duck*np.minimum(1,tt/1.2)*np.minimum(1,(DUR-tt)/1.8)).astype(np.float32); print("music bed mixed")
sf.write(f"{build}/mix_raw.wav",voice+sfx+pad*(0.0 if music.any() else 1.0)+music,SR)
subprocess.run(["ffmpeg","-y","-loglevel","error","-i",f"{build}/mix_raw.wav","-af",f"loudnorm=I=-16:TP=-1.5:LRA=7,afade=t=out:st={DUR-0.6}:d=0.6","-ar","48000",f"{build}/mix.wav"],check=True)
print("mix ok", len(voice)/SR)
