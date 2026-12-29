# Typed key (to add to sm.tsx): letter-by-letter KEY with a tick sound
Measured in DXtv: the KEY (caps, accent colour) reveals one letter at a time, ~30 letters/s in the reference (hype). For calm reels use 12-16 letters/s.

- `Key typed`: letters appear one by one starting at `at`, each fading 0 → 1 over 3 f with a 4-px y rise; a thin accent cursor bar (3 px)
  blinks while typing and disappears 6 f after the last letter; the word then settles 1.02 → 1.
- Sound: one soft key tick per letter (4-8 ms noise burst, low-passed at 6 kHz, -28 dB, pitch ±4 % random), plus a lower "land" tick on
  the last letter (-24 dB). Setup words keep the blur-fade (no ticks).
- Samples: synthesise 3 variants with numpy, or use CC0 keyboard ticks. `mix_check.py` must stay PASS.
