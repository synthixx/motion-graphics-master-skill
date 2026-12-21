"""Exact word timing: ASR (sherpa-onnx zipformer, token timestamps) on the final voice.wav, char-aligned to the SCRIPT words,
then onset-snapped to the audio energy. Rewrites words[].start/end in voice.json (est:false). Falls back silently (keeps estimates)
if sherpa_onnx/model is missing. Usage: align.py <workDir> <modelsDir>"""
import json, sys, difflib, re, numpy as np, soundfile as sf
d, md = sys.argv[1], sys.argv[2]
j = json.load(open(f"{d}/voice.json"))
try:
    import sherpa_onnx, scipy.signal as sg
    r = sherpa_onnx.OnlineRecognizer.from_transducer(tokens=f"{md}/tokens.txt", encoder=f"{md}/encoder-epoch-99-avg-1.int8.onnx", decoder=f"{md}/decoder-epoch-99-avg-1.int8.onnx", joiner=f"{md}/joiner-epoch-99-avg-1.int8.onnx", num_threads=2, sample_rate=16000, feature_dim=80, decoding_method="greedy_search", enable_endpoint_detection=False)
except Exception as e:
    print("align: unavailable (%s) - keeping estimated timing" % e); sys.exit(0)
x, sr = sf.read(f"{d}/voice.wav", dtype="float32")
if x.ndim > 1: x = x.mean(1)
x16 = sg.resample_poly(x, 16000, sr).astype(np.float32) if sr != 16000 else x
s = r.create_stream(); s.accept_waveform(16000, x16); s.accept_waveform(16000, np.zeros(8000, dtype=np.float32)); s.input_finished()
while r.is_ready(s): r.decode_stream(s)
res = r.get_result_all(s)
# ASR chars with times (token ts = emission time, ~1 token of lag)
ac, at = [], []
for tk, t in zip(res.tokens, res.timestamps):
    for ch in tk:
        if ch.isalpha(): ac.append(ch.lower()); at.append(t)
W = j["words"]; sc, sw = [], []
for i, w in enumerate(W):
    for ch in re.sub(r"[^a-z]", "", w["w"].lower()): sc.append(ch); sw.append(i)
sm = difflib.SequenceMatcher(None, "".join(sc), "".join(ac), autojunk=False)
ct = [None] * len(sc); nm = 0
for a, b, n in sm.get_matching_blocks():
    if n < 3: continue
    for k in range(n): ct[a + k] = at[b + k]; nm += 1
cov = nm / max(1, len(sc))
# per-word first/last matched char time; interpolate the rest by order
st = [None] * len(W); en = [None] * len(W)
for k, t in enumerate(ct):
    if t is None: continue
    i = sw[k]
    if st[i] is None: st[i] = t
    en[i] = t
tot = len(x) / sr
def fill(arr, default0):
    idx = [i for i, v in enumerate(arr) if v is not None]
    if not idx: return None
    out = list(arr)
    for i in range(len(arr)):
        if out[i] is None:
            p = max([k for k in idx if k < i], default=None); q = min([k for k in idx if k > i], default=None)
            if p is None: out[i] = max(0, arr[q] - 0.25 * (q - i))
            elif q is None: out[i] = arr[p] + 0.25 * (i - p)
            else: out[i] = arr[p] + (arr[q] - arr[p]) * (i - p) / (q - p)
    return out
# drop non-monotonic / outlier anchors (a stray 1-2 letter match far away must never drag later words)
def clean(arr):
    a = list(arr)
    ch = True
    while ch:
        ch = False; idx = [i for i, v in enumerate(a) if v is not None]
        for m, i in enumerate(idx):
            p_ = a[idx[m - 1]] if m > 0 else None; q_ = a[idx[m + 1]] if m + 1 < len(idx) else None
            if (p_ is not None and a[i] < p_) or (q_ is not None and a[i] > q_ and (p_ is None or q_ >= p_)):
                if q_ is not None and a[i] > q_: a[i] = None; ch = True; break
                if p_ is not None and a[i] < p_: a[i] = None; ch = True; break
            if p_ is not None and q_ is not None and not (p_ - 0.3 <= a[i] <= q_ + 0.3): a[i] = None; ch = True; break
            if q_ is not None and a[i] - (p_ if p_ is not None else a[i]) > 4.0: a[i] = None; ch = True; break
    return a
st = clean(st)
if cov < 0.5 or fill(st, 0) is None:
    print("align: low coverage %.0f%% - keeping estimated timing" % (cov * 100)); sys.exit(0)
st = fill(st, 0)
# emission lag: token ts arrive late. Estimate one global shift that best lands word starts on audio onsets, then snap each word to its local onset peak.
hop = int(sr * 0.005); n = len(x) // hop; rms = np.sqrt((x[:n * hop].reshape(n, hop) ** 2).mean(1)) + 1e-5
lg = np.log(rms); lg = np.convolve(lg, np.ones(3) / 3, "same"); on = np.maximum(0, lg[4:] - lg[:-4]); on = np.concatenate([np.zeros(2), on, np.zeros(2)])
def at_(t, pool=4):
    i = int(round(t / 0.005)); i = min(max(i, 0), n - 1); return on[max(0, i - pool):i + pool + 1].max() if len(on) else 0
best, bs = 0.0, -1
for sh in np.arange(-0.45, 0.101, 0.005):
    sc_ = sum(at_(t + sh) for t in st)
    if sc_ > bs: bs, best = sc_, sh
def snap(t):
    i = max(0, int(round((t + best) / 0.005))); i0, i1 = max(0, i - 12), min(n - 1, i + 12)
    seg = on[i0:i1 + 1]
    return (i0 + int(seg.argmax())) * 0.005 if seg.max() > 0.25 else (i * 0.005)
ns = [max(0.0, snap(t)) for t in st]
for i in range(1, len(ns)):
    if ns[i] < ns[i - 1] + 0.05: ns[i] = ns[i - 1] + 0.05
print("align: global lag %.3fs" % best)
for i, w in enumerate(W):
    w["start"] = round(ns[i], 3); w["end"] = round((ns[i + 1] - 0.015) if i + 1 < len(W) else min(tot, ns[i] + 0.5), 3)
    w["est"] = False; w["conf"] = 0.9
for p in j["phrases"]:  # phrase boundaries follow first/last word
    pass
j["aligned"] = True; json.dump(j, open(f"{d}/voice.json", "w"))
print("align: %.0f%% chars matched, %d words timed from audio" % (cov * 100, len(W)))
