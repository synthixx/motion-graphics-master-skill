"""Voice energy: YIN pitch (IQR in semitones, robust to octave errors) + word-level loudness spread + speed.
usage: python voice_energy.py <audio_or_video> <transcript.json|-> [label]
"""
import json, subprocess, sys, numpy as np

def yin(x, sr, fl=1024, hop=256, fmin=70, fmax=350, th=0.15):
    lo, hi = sr // fmax, sr // fmin; out = []
    for i in range(0, len(x) - fl - hi, hop):
        f = x[i:i + fl + hi]
        if (f[:fl] ** 2).mean() < 1e-5: continue
        d = np.array([((f[:fl] - f[t:t + fl]) ** 2).sum() for t in range(hi + 1)])
        c = d[1:] * np.arange(1, hi + 1) / np.maximum(np.cumsum(d[1:]), 1e-9)
        cand = np.nonzero(c[lo - 1:] < th)[0]
        if len(cand): out.append(sr / (cand[0] + lo))
    return np.array(out)

p, tj = sys.argv[1], sys.argv[2]; label = sys.argv[3] if len(sys.argv) > 3 else p
sr = 16000
a = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-f', 'f32le', '-ac', '1', '-ar', str(sr), '-'],
                                 capture_output=True).stdout, np.float32)
if tj != '-':
    j = json.load(open(tj, encoding='utf-8'))
    W = [w for s in j['segments'] for w in s.get('words', [])]
    W = [(w['s'], w['e']) for w in W if w['e'] - w['s'] > 0.08]
else:
    W = [(0, len(a) / sr)]
seg = np.concatenate([a[int(s * sr):int(e * sr)] for s, e in W])[: sr * 40]
f0 = yin(seg, sr)
st = 12 * np.log2(f0 / np.median(f0))
wdb = [20 * np.log10(np.sqrt((a[int(s * sr):int(e * sr)] ** 2).mean()) + 1e-7) for s, e in W]
span = W[-1][1] - W[0][0]
print(json.dumps(dict(label=label, w_per_s=round(len(W) / span, 2), pitch_hz=round(float(np.median(f0)), 1),
                      pitch_iqr_st=round(float(np.percentile(st, 75) - np.percentile(st, 25)), 2),
                      pitch_p10_p90_st=round(float(np.percentile(st, 90) - np.percentile(st, 10)), 2),
                      word_db_sd=round(float(np.std(wdb)), 2))))
