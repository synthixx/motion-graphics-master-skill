"""Use a recorded / externally generated voice (any language, incl. Urdu/Arabic): import_voice.py <script.txt> <workDir> <audio file>
Words are timed proportionally to character count inside the voiced span of each sentence (silence-split). Exact enough for +-120 ms; use English TTS + align.py for +-40 ms."""
import json, os, re, subprocess, sys, numpy as np, soundfile as sf
script, out, src = sys.argv[1:4]; os.makedirs(out, exist_ok=True)
subprocess.run(["ffmpeg","-y","-loglevel","error","-i",src,"-ar","24000","-ac","1",f"{out}/voice.wav"],check=True)
x, sr = sf.read(f"{out}/voice.wav", dtype="float32"); hop = int(sr*0.01); n = len(x)//hop; rms = np.sqrt((x[:n*hop].reshape(n,hop)**2).mean(1)); thr = max(0.004, 0.03*rms.max()); voiced = rms > thr
idx = np.where(voiced)[0]; t0, t1 = (idx[0]*0.01, (idx[-1]+1)*0.01) if len(idx) else (0, len(x)/sr)
text = open(script, encoding="utf8").read().strip(); sents = [s.strip() for s in re.split(r"(?<=[.!?\u0964\u061f])\s+", text) if s.strip()]
# sentence boundaries = the (len(sents)-1) longest silences inside the voiced span
gaps = []; i = idx[0] if len(idx) else 0
while i < (idx[-1] if len(idx) else 0):
    if not voiced[i]:
        k = i
        while k < n and not voiced[k]: k += 1
        gaps.append((k-i, i*0.01, k*0.01)); i = k
    else: i += 1
cut = sorted(sorted(gaps, reverse=True)[:max(0,len(sents)-1)], key=lambda g: g[1])
bounds = [t0] + [(g[1]+g[2])/2 for g in cut] + [t1]
if len(bounds) != len(sents)+1: bounds = list(np.linspace(t0, t1, len(sents)+1))
words, phrases = [], []
for s, a, b in zip(sents, bounds[:-1], bounds[1:]):
    toks = s.split(); tot = sum(len(w)+1 for w in toks); c = a
    for w in toks:
        d = (b-a)*(len(w)+1)/tot; words.append({"w": w, "start": round(c,3), "end": round(c+d*0.92,3), "conf": 0.4, "est": True}); c += d
    phrases.append({"text": s, "start": round(a,3), "end": round(b,3)})
json.dump({"phrases": phrases, "words": words, "total": round(len(x)/sr,3)}, open(f"{out}/voice.json","w")); print("imported voice", round(len(x)/sr,2), "s,", len(words), "words")
