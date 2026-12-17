#!/usr/bin/env python3
"""Create deterministic, original audio beds for the optional audiovisual CI fixture.

These deliberately simple sounds test the audio routing/mix pipeline. They are not
presented as production music or a substitute for licensed soundtrack selection.
"""
import math
import struct
import wave
from pathlib import Path

ROOT = Path("public/audio")
ROOT.mkdir(parents=True, exist_ok=True)
RATE, DURATION = 48000, 35.0


def write_wav(path, samples, channels=1):
    with wave.open(str(path), "wb") as out:
        out.setnchannels(channels)
        out.setsampwidth(2)
        out.setframerate(RATE)
        packed = bytearray()
        for sample in samples:
            packed.extend(struct.pack("<h", max(-32767, min(32767, int(sample * 32767)))))
        out.writeframes(packed)


def music_bed():
    # A quiet, warm chord pad with slow changes and a restrained pulse.
    chords = [(110.00, 164.81, 220.00), (98.00, 146.83, 196.00),
              (130.81, 196.00, 261.63), (87.31, 130.81, 174.61)]
    total = int(RATE * DURATION)
    stereo = []
    for i in range(total):
        t = i / RATE
        chord = chords[min(3, int(t // 8.75))]
        fade = min(1.0, t / 1.5, (DURATION - t) / 2.0)
        pulse = 0.82 + 0.18 * math.sin(2 * math.pi * 0.22 * t)
        value = sum(math.sin(2 * math.pi * f * t + j * 0.23) / (j + 1)
                    for j, f in enumerate(chord)) / 1.83
        value = 0.055 * fade * pulse * value
        stereo.extend((value, value * 0.985))
    write_wav(ROOT / "music-bed.wav", stereo, channels=2)


def soft_hit():
    # Soft low transient plus a short filtered-noise-like decay.
    count = int(RATE * 0.42)
    mono = []
    for i in range(count):
        t = i / RATE
        env = math.exp(-t * 12.0)
        low = math.sin(2 * math.pi * (78 - 28 * t) * t)
        tick = math.sin(2 * math.pi * 920 * t) * math.exp(-t * 45)
        mono.append(0.22 * env * low + 0.035 * tick)
    write_wav(ROOT / "soft-hit.wav", mono)


if __name__ == "__main__":
    music_bed()
    soft_hit()
    print("Generated test-only music bed and soft impact SFX in public/audio/")
