#!/usr/bin/env python3
"""Generate a deterministic, short WAV tone for the Remotion audio-track smoke fixture."""
import math
import struct
import wave
from pathlib import Path

out = Path("public/test-tone.wav")
out.parent.mkdir(parents=True, exist_ok=True)
sample_rate = 24000
duration = 0.35
frames = int(sample_rate * duration)
with wave.open(str(out), "wb") as wav:
    wav.setnchannels(1)
    wav.setsampwidth(2)
    wav.setframerate(sample_rate)
    samples = bytearray()
    for i in range(frames):
        t = i / sample_rate
        fade = min(1.0, t / 0.015, (duration - t) / 0.04)
        value = int(0.18 * max(0.0, fade) * math.sin(2 * math.pi * 660 * t) * 32767)
        samples.extend(struct.pack("<h", value))
    wav.writeframes(samples)
print(f"Generated {out} ({frames} samples @ {sample_rate} Hz)")
