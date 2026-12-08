"""voice_check.py — find TTS glitches in a voice file before any scene is planned on it.

Usage:  python <skill>/scripts/voice_check.py <vo.wav> [--png spec.png]
Flags  (exit 1 if any):
  BURST  >= 0.16 s of loud audio with no pitch (harmonic autocorr < 0.35): Chatterbox's breathy "shhh" burst.
         Measured 2026-12-06: this rule found exactly the 3 bursts a listener heard in 47 s, zero false hits on speech.
  CLICK  a sample jump > 40x the local median jump (hard splice / cut without fade).
  GAP    silence > 0.9 s inside the file (dead air).
Also writes a log spectrogram (--png) — look at it: bursts are bright full-height columns between lines.
"""
import argparse, subprocess, sys
import numpy as np
import soundfile as sf


def scan(x, sr):
    hop, win = sr // 50, 1024
    n = max(0, (len(x) - win) // hop + 1)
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


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('wav')
    ap.add_argument('--png')
    a = ap.parse_args()
    x, sr = sf.read(a.wav, dtype='float32')
    x = x.mean(1) if x.ndim > 1 else x
    hits = scan(x, sr)
    for s, e, k in hits:
        print(f'{k:5s} {s:7.2f}s' + (f' - {e:.2f}s' if e > s else ''))
    print(f'{len(hits)} issue(s) in {len(x) / sr:.1f}s')
    if a.png:
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', a.wav, '-lavfi', 'showspectrumpic=s=2400x420:legend=1:scale=log', a.png], check=True)
    sys.exit(1 if hits else 0)
