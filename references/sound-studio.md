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


## Compiled sound events

For a V4 visual plan, each SFX event is attached to the exact visual event frame and carries a local asset path:
`frame`, `kind`, `intent`, `src`, optional `volume` (0–1), `duration_frames`,
`trim_start_frames`, `fade_in_frames` and `fade_out_frames`. Store files under the project's Remotion
`public/sfx/` directory and register them in `media.json`; run `python scripts/media.py check`
before public/commercial delivery. Run `python scripts/sound_check.py motion-timeline.json --project .` to verify event frames, asset paths, manifest rights, fades and same-frame collisions.

Mount `<VisualPlanSoundEvents timeline={compiledTimeline} />` beside the visual renderer.
It schedules each local SFX at its authored frame and applies its fades. The validator rejects remote/unsafe
paths, out-of-scene frames, invalid volumes and two SFX landing on the same frame. Voice and music are separate
buses: use `<VoiceAwareMusic src="music/bed.mp3" words={words} />` for a looped music bed that rises gently
in measured speech pauses. With `beats.py` output, pass `energy={beats.energy}` and `startSeconds={beats.start}`:
the bed under the voice is pulled down on the track's loud passages (to its median level, never boosted), pauses keep
the music's own shape. Preserve supplied narration as its own audio track; do not place voice inside SFX events.

The Remotion fixture generates a short test tone at build time and checks that the rendered visual-plan MP4
contains an audio stream. That proves event scheduling/render integration, not subjective sound quality.
Use `scripts/mix_check.py` on the complete film to measure integrated loudness, true peak and voice-to-bed gap.
