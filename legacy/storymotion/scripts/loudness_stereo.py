"""Real (stereo) loudness of an export. mix_check.py reads a mono downmix and shows ~3 dB LOWER than the file really is.
usage: python loudness_stereo.py reel.mp4   -> prints LUFS / true peak and PASS (target -14 +-1.5 LUFS, TP <= -1 dBTP)"""
import subprocess, sys, re
r = subprocess.run(["ffmpeg", "-hide_banner", "-i", sys.argv[1], "-vn", "-af", "loudnorm=print_format=summary", "-f", "null", "-"], capture_output=True, text=True).stderr
i = float(re.search(r"Input Integrated:\s+(-?[\d.]+)", r).group(1)); tp = float(re.search(r"Input True Peak:\s+(-?[\d.]+)", r).group(1))
print(f"{i} LUFS, true peak {tp} dBTP"); ok = -15.5 <= i <= -12.5 and tp <= -1.0; print("PASS" if ok else "FAIL (lower every audio layer by the overshoot; do not touch the voice with effects)"); sys.exit(0 if ok else 1)
