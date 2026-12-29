"""make_ticks.py: synthesise the soft typing sounds for storymotion (3 key ticks + 1 lower "land" tick), CC0 by construction.
usage: python make_ticks.py <public/sfx dir>      python make_ticks.py --selfcheck
Measured target (DXtv): ticks 4-8 ms, mostly 3-9 kHz; we play them at volume 0.1 (-20 dB) so they sit under the voice.
"""
import sys, wave
from pathlib import Path
import numpy as np

SR = 44100


def burst(ms: float, lo: float, hi: float, seed: int, thump: float = 0.0, decay: float = 5.0) -> np.ndarray:
    n = int(SR * ms / 1000)
    rng = np.random.default_rng(seed)
    x = rng.standard_normal(n)
    spec = np.fft.rfft(x); fr = np.fft.rfftfreq(n, 1 / SR)
    spec[(fr < lo) | (fr > hi)] = 0
    x = np.fft.irfft(spec, n)
    t = np.arange(n) / SR
    x *= np.exp(-t * decay * 1000 / ms)
    if thump:
        x += thump * np.sin(2 * np.pi * 150 * t) * np.exp(-t * 90)
    return x / (np.abs(x).max() + 1e-9)


def write(path: Path, x: np.ndarray):
    x = np.concatenate([np.zeros(int(SR * 0.002)), x, np.zeros(int(SR * 0.01))])
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((np.clip(x * 0.9, -1, 1) * 32767).astype(np.int16).tobytes())


def make(out: Path):
    out.mkdir(parents=True, exist_ok=True)
    for i, (lo, hi, ms) in enumerate([(2500, 7000, 7), (3200, 8500, 6), (2000, 6000, 8)], 1):
        write(out / f"type-tick-{i}.wav", burst(ms, lo, hi, seed=i * 11, thump=0.25))
    write(out / "type-land.wav", burst(22, 900, 5000, seed=77, thump=0.9, decay=3.5))


if __name__ == "__main__":
    if "--selfcheck" in sys.argv:
        import tempfile
        with tempfile.TemporaryDirectory() as t:
            make(Path(t))
            for n in ["type-tick-1.wav", "type-tick-2.wav", "type-tick-3.wav", "type-land.wav"]:
                with wave.open(str(Path(t) / n)) as w:
                    assert w.getframerate() == SR and 0.005 < w.getnframes() / SR < 0.06, n
        print("selfcheck ok"); sys.exit()
    make(Path(sys.argv[1]))
    print("wrote 4 typing sounds ->", sys.argv[1])
