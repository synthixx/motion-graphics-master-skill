#!/usr/bin/env python3
"""Voice Doctor: turn a raw home recording into a clean narration track, automatically.
  voice_doctor.py <script.txt> <recording> <outDir> [--pace tight|natural|calm] [--tempo auto|1.0] [--no-asr] [--no-dedupe]
Does: denoise (spectral gate + hum notch + high-pass), finds the script sentences in the recording with ASR, drops false starts /
repeated sentences (keeps the best take), normalises silence gaps, light EQ + compression + loudness (-16 LUFS), writes
voice.wav (24 kHz mono) + voice.json (phrases/words, same format as import_voice.py) + voice_report.json (what was wrong, what was fixed).
It cannot change HOW you speak (flat 'reading' delivery): the report measures that and says so."""
import json, os, re, subprocess, sys, difflib, tempfile
import numpy as np, soundfile as sf, scipy.signal as sg
A = sys.argv[1:]; script, src, out = A[0], A[1], A[2]; os.makedirs(out, exist_ok=True)
opt = lambda k, d=None: A[A.index(k) + 1] if k in A and A.index(k) + 1 < len(A) else d
PACE = opt("--pace", "natural"); TEMPO = opt("--tempo", "auto"); NOASR = "--no-asr" in A; NODEDUPE = "--no-dedupe" in A
GAP = {"tight": 0.22, "natural": 0.38, "calm": 0.55}.get(PACE, 0.38); INNER = {"tight": 0.18, "natural": 0.28, "calm": 0.4}.get(PACE, 0.28)
SR = 24000; HOP = int(SR * 0.01); report = {"pace": PACE, "fixed": [], "warnings": []}
ENG = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); MODELS = os.path.join(ENG, "cinema/models")

tmp = tempfile.mkdtemp(); raw = os.path.join(tmp, "in.wav")
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", src, "-vn", "-ac", "1", "-ar", str(SR), raw], check=True)
x, _ = sf.read(raw, dtype="float32"); x = x.astype(np.float32)
if len(x) < SR: sys.exit("recording too short")
def frames_db(y):
    n = len(y) // HOP; r = np.sqrt((y[:n * HOP].reshape(n, HOP) ** 2).mean(1) + 1e-12); return 20 * np.log10(r)
def pct(db, p): return float(np.percentile(db, p))
db0 = frames_db(x); floor0, speech0 = pct(db0, 10), pct(db0, 92)
report["before"] = {"noise_floor_db": round(floor0, 1), "speech_db": round(speech0, 1), "snr_db": round(speech0 - floor0, 1), "clipping_pct": round(float((np.abs(x) > 0.99).mean() * 100), 3), "seconds": round(len(x) / SR, 2)}
if report["before"]["clipping_pct"] > 0.05: report["warnings"].append("Recording clips (too loud). Move back from the mic or lower input gain; clipping cannot be repaired.")
if speech0 < -30: report["warnings"].append("Recording is very quiet; raise mic gain or get closer to the mic.")

# ---- 1. hum + high-pass
def hum_check(y):
    q = np.argsort(frames_db(y))[: max(20, len(y) // HOP // 8)]; seg = np.concatenate([y[i * HOP:(i + 1) * HOP * 4] for i in q[:200]])
    f, p = sg.welch(seg, SR, nperseg=8192); base = np.median(p[(f > 150) & (f < 400)]) + 1e-15; best = (0, 0)
    for h in (50, 60):
        r = p[(f > h - 1.5) & (f < h + 1.5)].max() / base
        if r > best[1]: best = (h, r)
    return best
hz, hr = hum_check(x)
sos = sg.butter(4, 75, "hp", fs=SR, output="sos"); y = sg.sosfilt(sos, x)
if hr > 30:
    for k in range(1, 5):
        b, a = sg.iirnotch(hz * k, 35, SR); y = sg.filtfilt(b, a, y)
    report["fixed"].append(f"removed {hz} Hz mains hum (+harmonics)")
# ---- 2. spectral-gate denoise (profile from the quietest frames of the recording itself)
def denoise(y, strength=1.0):
    f, t, Z = sg.stft(y, SR, nperseg=1024, noverlap=768); M = np.abs(Z); e = (M ** 2).sum(0)
    k = max(12, int(0.12 * len(e))); idx = np.argsort(e)[:k]; N = np.median(M[:, idx], axis=1, keepdims=True) + 1e-9
    G = np.clip(1 - (1.6 * strength) * N / (M + 1e-9), 0.07, 1.0)
    G = sg.medfilt2d(G, (3, 1)); out = np.empty_like(G); out[:, 0] = G[:, 0]
    for i in range(1, G.shape[1]): out[:, i] = np.maximum(G[:, i], out[:, i - 1] * 0.82)   # slow release: no musical-noise flutter
    out = sg.convolve2d(out, np.ones((1, 3)) / 3, mode="same", boundary="symm")
    _, r = sg.istft(Z * out, SR, nperseg=1024, noverlap=768); r = r[: len(y)]; return np.pad(r, (0, max(0, len(y) - len(r)))).astype(np.float32)
y = denoise(y) if report["before"]["snr_db"] < 45 else y
db1 = frames_db(y); floor1, speech1 = pct(db1, 10), pct(db1, 92)
report["after_denoise"] = {"noise_floor_db": round(floor1, 1), "snr_db": round(speech1 - floor1, 1)}
if floor1 < floor0 - 3: report["fixed"].append(f"noise reduced by about {round(floor0 - floor1)} dB")

# ---- 3. voiced regions (VAD)
thr = max(pct(db1, 10) + 9, speech1 - 32); voiced = db1 > thr
def close_runs(v, minlen):          # bridge short silences, drop tiny blips
    v = v.copy(); i = 0; n = len(v)
    while i < n:
        if not v[i]:
            k = i
            while k < n and not v[k]: k += 1
            if 0 < i and k < n and k - i < minlen: v[i:k] = True
            i = k
        else: i += 1
    i = 0
    while i < n:
        if v[i]:
            k = i
            while k < n and v[k]: k += 1
            if k - i < 8: v[i:k] = False
            i = k
        else: i += 1
    return v
v_words = close_runs(voiced, 12)          # bridges gaps < 120 ms (inside words)
v_utt = close_runs(v_words, 45)           # gaps < 450 ms stay inside one utterance
def runs(v):
    out = []; i = 0; n = len(v)
    while i < n:
        if v[i]:
            k = i
            while k < n and v[k]: k += 1
            out.append((i * 0.01, k * 0.01)); i = k
        else: i += 1
    return out
utts = runs(v_utt)
if not utts: sys.exit("no speech found in the recording")

# ---- 4. script + ASR
text = open(script, encoding="utf8").read().strip()
sents = [s.strip() for s in re.split(r"(?<=[.!?।؟])\s+", text) if s.strip()]
norm = lambda s: re.sub(r"[^a-z0-9]", "", s.lower())
asr_chars = None
if not NOASR:
    try:
        import sherpa_onnx
        r = sherpa_onnx.OnlineRecognizer.from_transducer(tokens=f"{MODELS}/tokens.txt", encoder=f"{MODELS}/encoder-epoch-99-avg-1.int8.onnx", decoder=f"{MODELS}/decoder-epoch-99-avg-1.int8.onnx", joiner=f"{MODELS}/joiner-epoch-99-avg-1.int8.onnx", num_threads=2, sample_rate=16000, feature_dim=80)
        y16 = sg.resample_poly(y, 2, 3).astype(np.float32); s = r.create_stream(); s.accept_waveform(16000, y16); s.accept_waveform(16000, np.zeros(8000, np.float32)); s.input_finished()
        while r.is_ready(s): r.decode_stream(s)
        res = r.get_result_all(s); asr_chars = [(ch.lower(), t) for tk, t in zip(res.tokens, res.timestamps) for ch in tk if ch.isalnum()]
    except Exception as e:
        report["warnings"].append(f"ASR unavailable ({str(e)[:60]}): cannot detect repeated takes; only noise/gaps were fixed")
def utt_text(a, b): return "".join(c for c, t in (asr_chars or []) if a - 0.15 <= t <= b + 0.35)
chosen = {}; junk = []
if asr_chars and not NODEDUPE:
    ut = [utt_text(a, b) for a, b in utts]; p = 0; takes = {}
    for i in range(len(utts)):
        best = (0.0, None, 1)
        for span in (1, 2, 3):
            if i + span > len(utts): break
            joined = "".join(ut[i:i + span])
            for k in range(max(0, p - 1), min(len(sents), p + 3)):
                sk = norm(sents[k]); 
                if not sk or not joined: continue
                sc = difflib.SequenceMatcher(None, joined, sk, autojunk=False).ratio() * min(1.0, len(joined) / max(1, 0.6 * len(sk)))
                if sc > best[0] + (0.02 if span > 1 else 0): best = (sc, k, span)
        sc, k, span = best
        if k is not None and sc >= 0.5:
            takes.setdefault(k, []).append((sc, i, span)); p = max(p, k + 1) if k >= p else p
            for j in range(1, span): pass
        else: junk.append(i)
    # skip utterances swallowed by multi-utterance spans
    for k, tl in takes.items():
        top = max(s for s, _, _ in tl); good = [t for t in tl if t[0] >= top - 0.06]; chosen[k] = good[-1]   # later take wins ties
    used = {j for k, (sc, i, sp) in chosen.items() for j in range(i, i + sp)}
    dropped = [i for k, tl in takes.items() for (sc, i, sp) in tl if (sc, i, sp) != chosen[k]]
    cov = len(chosen) / max(1, len(sents))
    report["script_match"] = {"sentences": len(sents), "found": len(chosen), "coverage": round(cov, 2), "extra_takes_removed": len(dropped), "unmatched_chunks": len(junk)}
    if cov < 0.6:
        report["warnings"].append("Could not find most script sentences in the audio (accent/noise or the recording differs from the script). Kept everything; only noise and gaps were fixed.")
        chosen = {}
    else:
        miss = [k + 1 for k in range(len(sents)) if k not in chosen]
        if miss: report["warnings"].append(f"Script sentences not found in the recording: {miss[:12]}")
        if dropped: report["fixed"].append(f"removed {len(dropped)} repeated/false-start take(s), kept the best one")
        if junk: report["fixed"].append(f"dropped {len(junk)} non-script chunk(s) (coughs, restarts, off-script talk)")
# ---- 5. assemble with controlled gaps
FADE = int(0.012 * SR); PAD = 0.07; TAIL = 0.14
def seg_audio(a, b):
    i0, i1 = max(0, int((a - PAD) * SR)), min(len(y), int((b + TAIL) * SR)); s = y[i0:i1].copy()
    # shrink long internal pauses
    vv = v_words[int(a * 100):int(b * 100)]; cut = []; i = 0
    while i < len(vv):
        if not vv[i]:
            k = i
            while k < len(vv) and not vv[k]: k += 1
            if k - i > 50: cut.append((i, k))
            i = k
        else: i += 1
    if not cut: return s
    parts = []; pos = 0; o = i0 / SR
    for (c0, c1) in cut:
        keep = int(INNER / 2 * SR); g0 = int((a + c0 * 0.01 - o) * SR); g1 = int((a + c1 * 0.01 - o) * SR)
        parts.append(s[pos:g0 + keep]); pos = g1 - keep
    parts.append(s[pos:]); res = parts[0]
    for q in parts[1:]:
        n = min(FADE, len(res), len(q)); f = np.linspace(0, 1, n, dtype=np.float32); res = np.concatenate([res[:-n], res[-n:] * (1 - f) + q[:n] * f, q[n:]])
    return res
order = []
if chosen:
    for k in sorted(chosen):
        sc, i, sp = chosen[k]; order.append((k, utts[i][0], utts[i + sp - 1][1]))
else:
    order = [(None, a, b) for a, b in utts]
    # gap-only mode: merge utterances separated by short gaps? keep each, normalise the gap between them
lead = 0.12; pieces = [np.zeros(int(lead * SR), np.float32)]; t = lead; phr = []
for n, (k, a, b) in enumerate(order):
    s = seg_audio(a, b); st = t + PAD; pieces.append(s); t += len(s) / SR
    label = sents[k] if k is not None else f"segment {n + 1}"; ends = label.rstrip()[-1:] if label else "."
    phr.append({"text": label, "start": round(st, 3), "end": round(t - TAIL * 0.6, 3)})
    g = GAP + (0.06 if ends in "?!" else 0); pieces.append(np.zeros(int(g * SR), np.float32)); t += g
rec = np.concatenate(pieces)[: int((t - GAP) * SR) + int(0.25 * SR)]
before_gaps = [round(utts[i + 1][0] - utts[i][1], 2) for i in range(len(utts) - 1)]
long_gaps = [g for g in before_gaps if g > 0.9]
if long_gaps: report["fixed"].append(f"shortened {len(long_gaps)} long silence(s) (up to {max(long_gaps):.1f}s) to {GAP:.2f}s")
report["seconds_before"] = round(len(x) / SR, 2)
# ---- 6. delivery measurements (pace + pitch variety)
words_n = len(text.split()); vt = sum(b - a for _, a, b in order) or 1; wpm = words_n / vt * 60
def f0_track(sig):
    fr = int(0.04 * SR); out = []
    for i in range(0, len(sig) - fr, HOP * 2):
        w = sig[i:i + fr]
        if np.sqrt((w ** 2).mean()) < 10 ** ((speech1 - 12) / 20): continue
        w = w - w.mean(); ac = np.correlate(w, w, "full")[fr - 1:]; lo, hi = int(SR / 350), int(SR / 70)
        if ac[0] <= 0: continue
        k = lo + int(np.argmax(ac[lo:hi]))
        if ac[k] / ac[0] > 0.45: out.append(SR / k)
    return np.array(out)
f0 = f0_track(rec); st_var = float(np.std(12 * np.log2(f0 / np.median(f0)))) if len(f0) > 30 else None
d = {"words_per_minute": round(wpm), "pitch_variation_semitones": None if st_var is None else round(st_var, 2)}
if st_var is not None and st_var < 2.2: d["delivery"] = "flat (reads like a book)"; report["warnings"].append("Delivery is flat: pitch barely moves. Cleaning cannot add emotion. Record with the Recording Coach (sentence by sentence, smile, stress the key word) or use the AI voice for this video.")
elif st_var is not None: d["delivery"] = "expressive"
if wpm < 130: report["warnings"].append(f"Slow pace ({round(wpm)} wpm); shorts feel best at 150-175. Tempo is lifted automatically unless --tempo 1.0.")
report["delivery"] = d
# ---- 7. polish chain + tempo + loudness
tempo = 1.0
if TEMPO == "auto": tempo = float(np.clip(150 / wpm, 1.0, 1.12)) if wpm < 140 else 1.0
else:
    try: tempo = float(TEMPO)
    except Exception: tempo = 1.0
raw2 = os.path.join(tmp, "asm.wav"); sf.write(raw2, rec, SR)
chain = "highpass=f=80,equalizer=f=250:t=q:w=1:g=-2,equalizer=f=3200:t=q:w=1:g=2.2,equalizer=f=7500:t=q:w=2:g=-2.5,acompressor=threshold=-22dB:ratio=2.2:attack=10:release=110:makeup=2"
if abs(tempo - 1) > 0.01: chain += f",atempo={tempo:.4f}"; report["fixed"].append(f"pace lifted x{tempo:.2f} (pitch preserved)")
chain += ",loudnorm=I=-16:TP=-1.5:LRA=9"
fin = os.path.join(out, "voice.wav"); subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", raw2, "-af", chain, "-ar", str(SR), "-ac", "1", fin], check=True)
z, _ = sf.read(fin, dtype="float32"); total = len(z) / SR
for p in phr: p["start"] = round(p["start"] / tempo, 3); p["end"] = round(p["end"] / tempo, 3)
words = []
for p in phr:
    toks = p["text"].split() if not p["text"].startswith("segment ") else []
    tot = sum(len(w) + 1 for w in toks); c = p["start"]; span = p["end"] - p["start"]
    for w in toks:
        dd = span * (len(w) + 1) / tot; words.append({"w": w, "start": round(c, 3), "end": round(c + dd * 0.92, 3), "conf": 0.4, "est": True}); c += dd
json.dump({"phrases": phr, "words": words, "total": round(total, 3), "source": "voice_doctor"}, open(os.path.join(out, "voice.json"), "w"))
dbf = frames_db(z); report["after"] = {"noise_floor_db": round(pct(dbf, 8), 1), "seconds": round(total, 2)}
json.dump(report, open(os.path.join(out, "voice_report.json"), "w"), indent=1)
print(f"voice doctor: {report['seconds_before']}s -> {round(total, 1)}s | " + "; ".join(report["fixed"] or ["nothing needed fixing"]))
for w_ in report["warnings"]: print("  ! " + w_)
