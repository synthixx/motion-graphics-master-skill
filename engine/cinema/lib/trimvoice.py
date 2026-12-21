"""Cut dead air out of the narration: every silent run longer than KEEP seconds is shortened to KEEP, and voice.json
(words, phrases, total) is re-timed to match. Idempotent (flag 'trimmed' in voice.json). Usage: trimvoice.py <workDir>"""
import json, sys, numpy as np, soundfile as sf
KEEP, MIN_RUN, FR = 0.16, 0.20, 0.01
d = sys.argv[1]; j = json.load(open(f"{d}/voice.json"))
if j.get("trimmed"): print("already trimmed"); sys.exit(0)
x, sr = sf.read(f"{d}/voice.wav", dtype="float32")
if x.ndim > 1: x = x.mean(1)
hop = int(sr * FR); n = len(x) // hop; rms = np.sqrt((x[:n * hop].reshape(n, hop) ** 2).mean(1)); thr = max(0.004, 0.02 * rms.max())
sil = rms < thr; runs = []; i = 0
while i < n:
    if sil[i]:
        k = i
        while k < n and sil[k]: k += 1
        if (k - i) * FR >= MIN_RUN: runs.append((i * FR, k * FR))
        i = k
    else: i += 1
cuts = []   # (start, end) seconds actually removed
for a, b in runs:
    if a < 0.05: cuts.append((0.0, max(0.0, b - 0.08)))            # leading: keep 80 ms
    elif b > len(x) / sr - 0.05: cuts.append((a + 0.25, b)) if b - a > 0.25 else None   # trailing: keep 250 ms
    elif b - a > KEEP: cuts.append((a + KEEP / 2, b - KEEP / 2))
cuts = [c for c in cuts if c and c[1] - c[0] > 0.02]
keep = []; pos = 0.0
for a, b in cuts: keep.append((pos, a)); pos = b
keep.append((pos, len(x) / sr))
fade = int(sr * 0.004); out = []
for a, b in keep:
    seg = x[int(a * sr):int(b * sr)].copy()
    if len(seg) > 2 * fade: seg[:fade] *= np.linspace(0, 1, fade); seg[-fade:] *= np.linspace(1, 0, fade)
    out.append(seg)
y = np.concatenate(out); sf.write(f"{d}/voice.wav", y, sr)
def remap(t): return t - sum(min(max(t - a, 0), b - a) for a, b in cuts)
for w in j["words"]: w["start"], w["end"] = round(remap(w["start"]), 3), round(remap(w["end"]), 3)
for p in j["phrases"]: p["start"], p["end"] = round(remap(p["start"]), 3), round(remap(p["end"]), 3)
old = j["total"]; j["total"] = round(len(y) / sr, 3); j["trimmed"] = True; json.dump(j, open(f"{d}/voice.json", "w"))
print(f"trimmed {len(cuts)} silences: {old:.2f}s -> {j['total']:.2f}s")
