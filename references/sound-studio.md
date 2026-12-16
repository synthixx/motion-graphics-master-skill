# Sound Studio

Treat sound as a designed layer, not a music file placed under narration.

## Buses
- **Voice:** primary intelligibility bus; preserve supplied voice and its timing. Do not re-voice user audio.
- **Music:** supports emotion and pacing; duck under speech using actual word/line intervals.
- **SFX:** meaningful events only; avoid a click on every movement. Use licensed or recorded effects with provenance.

## Mix policy
The v2 Director's values are starting targets, not universal laws: voice near -16 LUFS pre-mix, music roughly 18 dB below speech while speaking, effects typically 6–10 dB below voice, final master around -14 LUFS integrated and -1 dBTP ceiling. Adapt to platform, source and destination. Always report measured results from the rendered master, not assumed values.

## Checks
1. Voice is intelligible on phone speakers and does not clip.
2. Music ducking follows actual speech, including pauses.
3. SFX reinforce only important visual events.
4. No abrupt audio cut at chunk boundaries.
5. Measure integrated loudness, loudness range and true peak with FFmpeg `loudnorm` / analysis.
6. Keep a separate music-only / no-voice preview where useful.

Do not normalize every bus independently to the same loudness. Preserve dynamic contrast and disclose any unavailable measurement.
