#!/usr/bin/env python3
"""Standalone Kokoro TTS (kokoro-onnx; no mengine needed). Usage: kokoro_direct.py script.txt out_dir [voice] [speed]
Model files: $KOKORO_DIR (default /home/claude/vo) with kokoro-v1.0.onnx + voices-v1.0.bin.
Writes voice.wav (mono 24 kHz) + voice.json {phrases, words, total}. Word times are ESTIMATED (char-proportional inside each phrase, est=True)."""
import sys, os, re, json
import numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
script, out = sys.argv[1], sys.argv[2]; voice = sys.argv[3] if len(sys.argv) > 3 else 'am_adam'; speed = float(sys.argv[4]) if len(sys.argv) > 4 else 1.05
D = os.environ.get('KOKORO_DIR', '/home/claude/vo'); os.makedirs(out, exist_ok=True)
cands = [os.environ.get('KOKORO_DIR'), os.path.expanduser('~/kokoro_models'), '/home/claude/vo', D]
def _find(n):
    for d in cands:
        if d and os.path.exists(os.path.join(d, n)): return os.path.join(d, n)
mp = _find('kokoro-v1.0.onnx') or _find('kokoro-v1.0.int8.onnx'); vp = _find('voices-v1.0.bin')
if not (mp and vp): sys.exit('KOKORO MODEL FILES NOT FOUND. Run: bash cinema/setup.sh   (downloads them from GitHub). Do NOT substitute another voice.')
k = Kokoro(mp, vp)
LANG = os.environ.get('KOKORO_LANG', 'en-us')   # en-us | en-gb | hi | es | fr-fr | it | pt-br | ja | cmn
text = open(script, encoding='utf8').read().strip()
sents = [s.strip() for s in re.split(r'(?<=[.!?।؟])\s+', text) if s.strip()]
SR = 24000; PRE, GAP = 0.3, 0.18
audio = [np.zeros(int(PRE * SR), dtype=np.float32)]; t = PRE; phrases = []; words = []
for s in sents:
    y, sr = k.create(s.replace('—', ', '), voice=voice, speed=speed, lang=LANG); assert sr == SR
    y = y.astype(np.float32); dur = len(y) / SR; toks = s.split(); tot = sum(len(w) + 1 for w in toks); c = t
    for w in toks:
        d = dur * (len(w) + 1) / tot; words.append({"w": w, "start": round(c, 3), "end": round(c + d * 0.92, 3), "conf": 0.6, "est": True}); c += d
    phrases.append({"text": s, "start": round(t, 3), "end": round(t + dur, 3)}); audio.append(y); audio.append(np.zeros(int(GAP * SR), dtype=np.float32)); t += dur + GAP
y = np.concatenate(audio); sf.write(os.path.join(out, 'voice.wav'), y, SR)
json.dump({"phrases": phrases, "words": words, "total": round(len(y) / SR, 3)}, open(os.path.join(out, 'voice.json'), 'w'))
print('ok', round(len(y) / SR, 2), 's', len(words), 'words')
