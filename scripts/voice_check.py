"""voice_check.py — find TTS glitches in a voice file before any scene is planned on it.

Usage:  python <skill>/scripts/voice_check.py <vo.wav> [--words words.json] [--png spec.png]
Flags  (exit 1 if any):
  BURST  >= 0.16 s of loud audio with no pitch (harmonic autocorr < 0.35): Chatterbox's breathy "shhh" burst.
         Measured 2026-12-06: this rule found exactly the 3 bursts a listener heard in 47 s, zero false hits on speech.
         Other TTS (Kokoro, 2026-12-09): long "s/sh/z" sounds inside words also look pitchless; with --words, a burst
         inside a word that has such a letter is reported as `sibilant` and does not fail.
  CLICK  a sample jump > 40x the local median jump (hard splice / cut without fade).
  GAP    silence > 0.9 s inside the file (dead air).
Also writes a log spectrogram (--png) — look at it: bursts are bright full-height columns between lines.
"""
import argparse, json, re, subprocess, sys
import numpy as np
import soundfile as sf


def scan(x, sr):
    hop, win = sr // 50, 1024
    n = max(0, (len(x) - win) // hop + 1)
    if n == 0:  # shorter than one analysis window (~21 ms): nothing to scan
        return []
    fr = np.stack([x[i * hop:i * hop + win] * np.hanning(win) for i in range(n)])
    ac = np.fft.irfft(np.abs(np.fft.rfft(fr, 2 * win, axis=1)) ** 2, axis=1)[:, :win]
    hm = (ac[:, sr // 400:sr // 80] / (ac[:, :1] + 1e-9)).max(1)
    rms = np.sqrt((fr ** 2).mean(1))
    out = []
    bad = (rms > rms.max() * 0.05) & (hm < 0.35)
    bad = np.convolve(bad.astype(float), np.ones(5) / 5, 'same') >= 0.6
    quiet = rms < rms.max() * 0.01
    for mask, kind, min_s in ((bad, 'BURST', 0.16), (quiet, 'GAP', 0.9)):
        i = 0
        while i < n:
            j = i
            while j < n and mask[j]:
                j += 1
            if (j - i) * hop / sr >= min_s:
                out.append((i * hop / sr, j * hop / sr, kind))
            i = max(j, i + 1)
    d = np.abs(np.diff(x))
    med = np.convolve(d, np.ones(480) / 480, 'same') + 1e-4
    for k in np.flatnonzero(d > 40 * med):
        if not out or out[-1][2] != 'CLICK' or k / sr - out[-1][0] > 0.05:
            out.append((k / sr, k / sr, 'CLICK'))
    return sorted(out)


def classify(hits, ws):
    """BURST inside an s/sh/z word (±0.05 s), or starting <= 0.12 s after a word that ENDS in one (Whisper ends words
    early, the fricative tail sits just after), is `sibilant`; a burst in a real pause stays BURST"""
    sib = lambda s, e: any(w['start'] - 0.05 <= e and s <= w['end'] + 0.05 and re.search(r'[sxzcf]|sh|ch', w['text'].lower()) for w in ws)
    tail = lambda s: any(0 <= s - w['end'] <= 0.12 and re.search(r'(s|z|x|ce|sh|ch)\W*$', w['text'].lower()) for w in ws)
    return [(s, e, 'sibilant' if k == 'BURST' and (sib(s, e) or tail(s)) else k) for s, e, k in hits]


if __name__ == '__main__':
    if '--selfcheck' in sys.argv:  # a clean 200 Hz tone with one hard jump; a file shorter than one window
        t = np.sin(np.arange(48000) * 2 * np.pi * 200 / 48000).astype(np.float32); t[24000:24002] = (1, -1)
        assert [k for *_, k in scan(t, 48000)] == ['CLICK'] and scan(np.zeros(100, np.float32), 48000) == []
        print('selfcheck ok'); sys.exit()
    ap = argparse.ArgumentParser()
    ap.add_argument('wav')
    ap.add_argument('--png')
    ap.add_argument('--words', help='words.json: bursts inside s/sh/z words are sibilants, not glitches')
    a = ap.parse_args()
    x, sr = sf.read(a.wav, dtype='float32')
    x = x.mean(1) if x.ndim > 1 else x
    hits = scan(x, sr)
    if a.words:
        ws = json.load(open(a.words, encoding='utf-8'))['words']
        hits = classify(hits, ws)
    for s, e, k in hits:
        print(f'{k:5s} {s:7.2f}s' + (f' - {e:.2f}s' if e > s else ''))
    bad = [h for h in hits if h[2] != 'sibilant']
    print(f'{len(bad)} issue(s) in {len(x) / sr:.1f}s')
    if a.png:
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', a.wav, '-lavfi', 'showspectrumpic=s=2400x420:legend=1:scale=log', a.png], check=True)
    sys.exit(1 if bad else 0)
